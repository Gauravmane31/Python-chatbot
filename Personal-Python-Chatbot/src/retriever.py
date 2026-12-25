"""Bounded, intent-aware hybrid retrieval engine (TF-IDF + BM25 + phrase overlap + exact topic aliases)."""

from __future__ import annotations
import pickle
import re
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity

from .intent import detect_intent
from .knowledge_base import load_knowledge_base
from .preprocessing import content_tokens, expand_query, expand_query_with_corrections, normalize_text
from .vectorizer import BM25Index, build_representations

# Canonical core Python concepts mapped to their primary introductory KB entry ID.
# Applied ONLY on standalone topic lookups or simple definition queries (never OOD or multi-topic queries).
CORE_TOPIC_ALIASES: dict[str, str] = {
    "python": "py001",
    "python language": "py001",
    "python programming": "py001",
    "python overview": "py001",
    "python basics": "py001",
    "variable": "py002",
    "variables": "py002",
    "data type": "py003",
    "data types": "py003",
    "loop": "py008",
    "loops": "py008",
    "string": "py013",
    "strings": "py013",
    "list": "py015",
    "lists": "py015",
    "tuple": "py018",
    "tuples": "py018",
    "set": "py019",
    "sets": "py019",
    "dictionary": "py021",
    "dictionaries": "py021",
    "dict": "py021",
    "function": "py025",
    "functions": "py025",
    "def": "py025",
    "lambda": "py031",
    "recursion": "py032",
    "scope": "py033",
    "class": "py037",
    "classes": "py037",
    "oop": "py037",
    "object oriented programming": "py037",
    "object": "py038",
    "objects": "py038",
    "inheritance": "py040",
    "polymorphism": "py041",
    "encapsulation": "py042",
    "abstraction": "py043",
    "exception": "py049",
    "exceptions": "py049",
    "exception handling": "py049",
    "file handling": "py055",
    "iterator": "py061",
    "iterators": "py061",
    "generator": "py062",
    "generators": "py062",
    "decorator": "py063",
    "decorators": "py063",
    "module": "py064",
    "modules": "py064",
    "package": "py065",
    "packages": "py065",
    "virtual environment": "py066",
    "gil": "py489",
    "gil global interpreter lock": "py489",
    "mro": "py464",
    "mro method resolution order": "py464",
    "coroutine": "py491",
    "coroutines": "py491",
    "asyncio": "py492",
    "async": "py491",
    "dataclass": "py465",
    "dataclasses": "py465",
    "descriptor": "py467",
    "descriptors": "py467",
    "metaclass": "py538",
    "metaclasses": "py538",
}

SIMPLE_DEF_PREFIX_RE = re.compile(
    r"^(?:what is|what are|explain|define|introduce|tell me about|overview of|basics of|learn)"
    r"(?:\s+(?:a|an|the))?"
    r"(?:\s+python)?\s+(.+?)\s*$",
    re.I,
)


def _match_core_topic_id(expanded_query: str) -> str | None:
    """Return primary intro KB ID if query is a standalone topic or simple definition request."""
    q = expanded_query.strip().lower()
    if not q:
        return None
    if q in CORE_TOPIC_ALIASES:
        return CORE_TOPIC_ALIASES[q]
    if q in {"what is python", "explain python", "introduce python", "learn python", "about python"}:
        return "py001"
    m = SIMPLE_DEF_PREFIX_RE.match(q)
    if m:
        candidate = m.group(1).strip()
        # Strip trailing 'in python'
        candidate = re.sub(r"\s+in\s+python$", "", candidate).strip()
        if candidate in CORE_TOPIC_ALIASES:
            return CORE_TOPIC_ALIASES[candidate]
    return None


def _normalize_for_phrase(text: str) -> str:
    return normalize_text(text)


class Retriever:
    def __init__(
        self,
        records: list[dict],
        vectorizer_path: str | Path,
        threshold: float = 0.30,
        weights: dict | None = None,
        mode: str = "hybrid_tfidf_bm25",
    ):
        self.records = records
        self.mode = mode
        self.threshold = float(threshold)
        self.weights = weights or {"tfidf": 0.55, "bm25": 0.30, "phrase": 0.15}
        with Path(vectorizer_path).open("rb") as handle:
            self.vectorizer = pickle.load(handle)

        representations = build_representations(records)
        self.entry_matrix = self.vectorizer.transform(representations)
        self.bm25 = BM25Index([content_tokens(rep) for rep in representations])
        self._id_to_index = {r["id"]: i for i, r in enumerate(records)}
        self._record_phrases: list[str] = [
            _normalize_for_phrase(
                " ".join([
                    str(r.get("question", "")),
                    str(r.get("topic", "")),
                    " ".join(str(p) for p in r.get("alternative_phrasings", [])),
                ])
            )
            for r in records
        ]
        self._record_keywords: list[set[str]] = [
            {str(k).lower() for k in r.get("keywords", [])}
            for r in records
        ]

    @classmethod
    def from_paths(
        cls,
        knowledge_path: str | Path,
        vectorizer_path: str | Path,
        threshold: float = 0.30,
    ):
        return cls(load_knowledge_base(knowledge_path), vectorizer_path, threshold)

    def _compute_scores(self, query: str, expanded: str, intent_info: dict, core_topic_id: str | None) -> list[dict]:
        q_norm = _normalize_for_phrase(expanded)
        q_tokens = set(content_tokens(query))

        q_vec = self.vectorizer.transform([expanded])
        tfidf_scores = cosine_similarity(q_vec, self.entry_matrix)[0]
        bm25_raw = self.bm25.score_query(query)

        w_tfidf = self.weights["tfidf"]
        w_bm25 = self.weights["bm25"]
        w_phrase = self.weights["phrase"]

        errors_lower = {e.lower() for e in intent_info.get("errors_mentioned", [])}
        intent_name = intent_info.get("intent", "general")

        scored: list[dict] = []
        for idx, record in enumerate(self.records):
            raw_tfidf = float(max(0.0, min(1.0, tfidf_scores[idx])))
            raw_bm25 = float(bm25_raw[idx])
            bm25_norm = raw_bm25 / (raw_bm25 + 6.0) if raw_bm25 > 0 else 0.0

            kws = self._record_keywords[idx]
            kw_overlap = (len(q_tokens & kws) / max(len(q_tokens), 1)) if q_tokens else 0.0
            exact_hit = 1.0 if (len(q_norm) >= 4 and q_norm in self._record_phrases[idx]) else 0.0
            phrase_score = min(1.0, 0.55 * kw_overlap + 0.45 * exact_hit)

            if self.mode == "tfidf_only":
                ranking = raw_tfidf
            elif self.mode == "bm25_only":
                ranking = bm25_norm
            elif self.mode == "tfidf_bm25":
                ranking = 0.65 * raw_tfidf + 0.35 * bm25_norm
            else:
                ranking = w_tfidf * raw_tfidf + w_bm25 * bm25_norm + w_phrase * phrase_score

            # Gentle, bounded intent-aware alignment (never exceeding 1.0)
            intent_bonus = 0.0
            is_exact_topic = bool(core_topic_id and record["id"] == core_topic_id)
            if is_exact_topic:
                # Deterministic bounded boost so core topic intros rank #1 cleanly
                # without lowering the global threshold for OOD queries.
                intent_bonus = 0.38
            elif errors_lower and (errors_lower & kws):
                intent_bonus = 0.08
            elif intent_name == "comparison" and (
                record.get("comparison_table")
                or " vs " in record.get("topic", "").lower()
                or "difference" in record.get("question", "").lower()
            ):
                intent_bonus = 0.04
            elif intent_name == "complexity" and record.get("time_complexity"):
                intent_bonus = 0.04

            final_score = min(1.0, max(0.0, ranking + intent_bonus * (1.0 - ranking)))

            scored.append({
                "index": idx,
                "score": round(final_score, 4),
                "raw_tfidf": round(raw_tfidf, 4),
                "bm25_score": round(raw_bm25, 4),
                "bm25_norm": round(bm25_norm, 4),
                "phrase_overlap": round(phrase_score, 4),
                "intent_bonus": round(intent_bonus, 4),
                "exact_topic_match": is_exact_topic,
            })
        return scored

    def retrieve(
        self,
        question: str,
        top_k: int = 3,
        category_filter: str | None = None,
        difficulty_filter: str | None = None,
    ) -> dict:
        if not isinstance(question, str) or not question.strip():
            return {
                "accepted": False,
                "matches": [],
                "intent": {"intent": "general", "errors_mentioned": [], "has_code": False},
                "typo_corrections": [],
                "expanded_query": "",
                "exact_topic_match": False,
                "rejection_reason": "empty_query",
                "fallback": "Please enter a Python programming question.",
                "matched_question": None,
            }

        intent_info = detect_intent(question)
        expanded, corrections = expand_query_with_corrections(question)
        core_topic_id = None
        if not intent_info["is_non_tech_ood"] and not intent_info["is_unsupported_tech"] and not intent_info["has_code"]:
            core_topic_id = _match_core_topic_id(expanded)

        scored = self._compute_scores(question, expanded, intent_info, core_topic_id)

        if category_filter:
            cf = category_filter.lower()
            scored = [s for s in scored if self.records[s["index"]]["category"].lower() == cf]
        if difficulty_filter:
            df = difficulty_filter.lower()
            scored = [s for s in scored if self.records[s["index"]]["difficulty"].lower() == df]

        scored.sort(key=lambda item: (item["score"], item["raw_tfidf"], item["bm25_norm"]), reverse=True)
        matches = [
            {
                "record": self.records[item["index"]],
                "score": item["score"],
                "raw_tfidf": item["raw_tfidf"],
                "bm25_score": item["bm25_score"],
                "bm25_norm": item["bm25_norm"],
                "phrase_overlap": item["phrase_overlap"],
                "intent_bonus": item["intent_bonus"],
                "exact_topic_match": item["exact_topic_match"],
            }
            for item in scored[:top_k]
        ]

        top_score = matches[0]["score"] if matches else 0.0
        top_exact_topic = bool(matches and matches[0]["exact_topic_match"])
        rejection_reason = None
        if intent_info["is_non_tech_ood"]:
            accepted = False
            rejection_reason = "out_of_domain"
        elif intent_info["is_unsupported_tech"] and top_score < 0.65:
            accepted = False
            rejection_reason = "unsupported_technology"
        elif len(question.strip()) < 2:
            accepted = False
            rejection_reason = "query_too_short"
        elif not matches or (top_score < self.threshold and not top_exact_topic):
            accepted = False
            rejection_reason = "below_threshold"
        else:
            accepted = True

        return {
            "accepted": accepted,
            "matches": matches,
            "intent": intent_info,
            "typo_corrections": corrections,
            "expanded_query": expanded,
            "exact_topic_match": top_exact_topic,
            "rejection_reason": rejection_reason,
            "threshold": self.threshold,
            "score_semantics": "ranking_score in [0, 1] (not a probability)",
            "matched_question": matches[0]["record"]["question"] if matches else None,
        }

    def get_by_id(self, entry_id: str) -> dict | None:
        idx = self._id_to_index.get(entry_id)
        return self.records[idx] if idx is not None else None
