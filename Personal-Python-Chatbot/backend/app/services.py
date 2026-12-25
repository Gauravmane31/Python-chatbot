"""Application services: retrieval orchestration, context, curriculum, glossary, practice, persistence."""

from __future__ import annotations
import json
import logging
import random
import time
from collections import Counter
from datetime import datetime, timezone

from src.code_analyzer import analyze_code
from src.context import resolve_context
from src.freshness import check_artifact_freshness
from src.knowledge_base import load_knowledge_base
from src.retriever import Retriever

from .core import (
    CONVERSATIONS_PATH, EVAL_SUMMARY_PATH, BASELINE_EVAL_PATH, METHOD_COMPARISON_PATH,
    FEEDBACK_PATH, KB_AUDIT_PATH, CODE_VALIDATION_PATH, KNOWLEDGE_PATH,
    MAX_CONVERSATIONS, MAX_FEEDBACK_ENTRIES, MAX_MESSAGES_PER_CONVERSATION,
    METADATA_PATH, TAXONOMY_PATH, VECTORIZER_PATH,
)
from .storage import JsonStore, validate_conversation_id

logger = logging.getLogger(__name__)

FALLBACK_MESSAGES = {
    "out_of_domain": (
        "This looks like a non-Python question outside my knowledge base. "
        "I'm a focused Python learning assistant—try asking about Python syntax, "
        "data structures, standard library modules, debugging, or algorithms."
    ),
    "unsupported_technology": (
        "That question appears to be about a non-Python framework or language outside my scope. "
        "I cover core Python, its standard library, NumPy/Pandas/scikit-learn, FastAPI/Flask, and Python engineering practices."
    ),
    "query_too_short": "Please enter a slightly longer Python question or keyword (at least 2 characters).",
    "below_threshold": (
        "I couldn't find a sufficiently strong match in my Python knowledge base. "
        "Try rephrasing with more Python context or explore one of the closely related topics below."
    ),
}


def _select_answer_for_level(record: dict, level: str) -> tuple[str, str]:
    """Return (primary_answer, explanation_note) adapted to the chosen learning level."""
    short = record.get("short_answer") or record["answer"]
    beginner = record.get("beginner_explanation") or short
    explanation = record.get("explanation") or ""
    detailed = record.get("detailed_answer") or record["answer"]

    if level == "beginner":
        return beginner, short if short != beginner else explanation
    if level == "advanced":
        extra = f"\n\nComplexity: {record['time_complexity']}" if record.get("time_complexity") else ""
        return f"{detailed}{extra}", explanation
    # intermediate (default)
    return detailed, explanation


def _format_matches(matches: list[dict]) -> list[dict]:
    """Strip bloated fields while preserving full transparent retrieval breakdown."""
    formatted = []
    for m in matches:
        r = m["record"]
        formatted.append({
            "id": r["id"],
            "question": r["question"],
            "topic": r.get("topic"),
            "category": r["category"],
            "difficulty": r["difficulty"],
            "score": m["score"],
            "raw_tfidf": m.get("raw_tfidf", m["score"]),
            "bm25_score": m.get("bm25_score", 0.0),
            "bm25_norm": m.get("bm25_norm", 0.0),
            "phrase_overlap": m.get("phrase_overlap", 0.0),
            "intent_bonus": m.get("intent_bonus", 0.0),
            "record": {
                "id": r["id"],
                "question": r["question"],
                "topic": r.get("topic"),
                "category": r["category"],
                "difficulty": r["difficulty"],
            },
        })
    return formatted


class ChatService:
    def __init__(self):
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.records = load_knowledge_base(KNOWLEDGE_PATH)
        self._id_map = {r["id"]: r for r in self.records}
        self.taxonomy = (
            json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
            if TAXONOMY_PATH.exists()
            else {"version": "2.0.0", "categories": []}
        )
        self.metadata = (
            json.loads(METADATA_PATH.read_text(encoding="utf-8"))
            if METADATA_PATH.exists()
            else {}
        )
        threshold = float(self.metadata.get("threshold", 0.30))
        weights = self.metadata.get("ranking_weights")
        mode = self.metadata.get("retrieval_mode", "hybrid_tfidf_bm25")
        self.retriever = Retriever(self.records, VECTORIZER_PATH, threshold, weights=weights, mode=mode)
        self.threshold = threshold
        self.retrieval_mode = mode
        self.freshness = check_artifact_freshness(KNOWLEDGE_PATH, METADATA_PATH, VECTORIZER_PATH)
        if not self.freshness.get("fresh"):
            logger.warning("Model artifact freshness warning: %s", self.freshness)

        self.conv_store = JsonStore(CONVERSATIONS_PATH, max_items=MAX_CONVERSATIONS)
        self.feedback_store = JsonStore(FEEDBACK_PATH, max_items=MAX_FEEDBACK_ENTRIES)

    def model_info(self) -> dict:
        return {
            "version": self.metadata.get("version", "2.0.0"),
            "entry_count": len(self.records),
            "category_count": len({r["category"] for r in self.records}),
            "threshold": self.threshold,
            "retrieval_mode": self.retrieval_mode,
            "retrieval": self.metadata.get("vectorizer", "Hybrid TF-IDF + BM25"),
            "similarity": self.metadata.get("similarity", "cosine + okapi_bm25 + phrase_overlap"),
            "score_range": [0.0, 1.0],
            "score_semantics": "ranking_score in [0, 1] (not a calibrated probability)",
            "model_ready": True,
            "artifact_fresh": bool(self.freshness.get("fresh")),
            "freshness": self.freshness,
            "started_at": self.started_at,
        }

    def chat(
        self,
        question: str,
        conversation_id: str | None = None,
        level: str = "intermediate",
        category: str | None = None,
    ) -> dict:
        started = time.perf_counter()
        conv_id = validate_conversation_id(conversation_id)
        existing_conv = self.get_conversation(conv_id)
        prior_messages = existing_conv.get("messages", []) if existing_conv else []

        ctx = resolve_context(question, prior_messages)
        effective_query = ctx["effective_query"]
        result = self.retriever.retrieve(effective_query, top_k=3, category_filter=category)
        intent_info = result.get("intent", {})

        # Static AST code analysis if user included a Python snippet
        code_analysis = None
        ast_linked_record = None
        if intent_info.get("has_code") and intent_info.get("code_snippet"):
            code_analysis = analyze_code(intent_info["code_snippet"])
            for finding in code_analysis.get("findings", []):
                rid = finding.get("related_id")
                if rid and rid in self._id_map:
                    finding["related_question"] = self._id_map[rid]["question"]
                    if ast_linked_record is None:
                        ast_linked_record = self._id_map[rid]

        matches_fmt = _format_matches(result.get("matches", []))
        typo_corrections = result.get("typo_corrections", [])

        # Separate 3 clean response modes:
        # 1. "retrieval"     — KB match met threshold
        # 2. "code_analysis" — Retrieval fell below threshold, but AST caught a known issue mapped to a KB entry
        # 3. "fallback"      — Neither retrieval nor AST analysis matched a known concept
        if result["accepted"]:
            response_mode = "retrieval"
            chosen_record = result["matches"][0]["record"]
        elif ast_linked_record is not None:
            response_mode = "code_analysis"
            chosen_record = ast_linked_record
        else:
            response_mode = "fallback"
            chosen_record = None

        if response_mode == "fallback":
            reason = result.get("rejection_reason") or "below_threshold"
            payload = {
                "conversation_id": conv_id,
                "accepted": False,
                "response_mode": "fallback",
                "rejection_reason": reason,
                "answer": FALLBACK_MESSAGES.get(reason, FALLBACK_MESSAGES["below_threshold"]),
                "short_answer": None,
                "beginner_explanation": None,
                "explanation": None,
                "score": matches_fmt[0]["score"] if matches_fmt else 0.0,
                "threshold": self.threshold,
                "score_semantics": "ranking_score in [0, 1] (not a calibrated probability)",
                "level": level,
                "intent": intent_info.get("intent", "general"),
                "errors_mentioned": intent_info.get("errors_mentioned", []),
                "typo_corrections": typo_corrections,
                "exact_topic_match": False,
                "context_used": ctx["context_used"],
                "resolved_from": ctx["resolved_from"],
                "effective_query": effective_query if ctx["context_used"] else None,
                "code_analysis": code_analysis,
                "matched_question": None,
                "topic": None,
                "source": None,
                "source_id": None,
                "record_id": None,
                "matches": matches_fmt,
                "related_topics": [],
                "related_entries": [],
                "prerequisites": [],
                "common_mistakes": [],
                "comparison_table": None,
                "time_complexity": None,
                "follow_up_suggestions": [
                    "Explain list vs tuple vs set vs dict",
                    "How do Python decorators work?",
                    "Why are mutable default arguments dangerous?",
                ],
                "latency_ms": round((time.perf_counter() - started) * 1000, 3),
            }
        else:
            assert chosen_record is not None
            record = chosen_record
            primary_answer, extra_note = _select_answer_for_level(record, level)
            if response_mode == "code_analysis":
                finding_msgs = [f.get("message", "") for f in (code_analysis or {}).get("findings", [])[:2]]
                lead = "Static AST analysis detected a Python issue in your snippet"
                if finding_msgs:
                    lead = f"{lead}:\n• " + "\n• ".join(finding_msgs)
                primary_answer = f"{lead}\n\nRelated concept — {record.get('topic') or record['question']}:\n{primary_answer}"
            topic = record.get("topic") or record["category"]

            prereqs = [
                {"id": pid, "topic": self._id_map[pid].get("topic") or self._id_map[pid]["question"], "question": self._id_map[pid]["question"]}
                for pid in record.get("prerequisites", []) if pid in self._id_map
            ]
            related_entries = [
                {"id": rid, "topic": self._id_map[rid].get("topic") or self._id_map[rid]["question"], "question": self._id_map[rid]["question"]}
                for rid in record.get("related_ids", []) if rid in self._id_map
            ]

            follow_ups = []
            if record.get("common_mistakes"):
                follow_ups.append("Common mistakes?")
            if related_entries:
                follow_ups.append(f"What about {related_entries[0]['topic']}?")
            if level != "beginner":
                follow_ups.append("Explain it simpler")
            else:
                follow_ups.append("Show a practical example")
            if record.get("time_complexity"):
                follow_ups.append("Time complexity?")
            follow_ups = list(dict.fromkeys(follow_ups))[:4]

            payload = {
                "conversation_id": conv_id,
                "accepted": True,
                "response_mode": response_mode,
                "rejection_reason": None if response_mode == "retrieval" else result.get("rejection_reason"),
                "answer": primary_answer,
                "short_answer": record.get("short_answer"),
                "beginner_explanation": record.get("beginner_explanation"),
                "explanation": extra_note,
                "score": matches_fmt[0]["score"] if matches_fmt else 0.0,
                "raw_tfidf": matches_fmt[0]["raw_tfidf"] if matches_fmt else 0.0,
                "bm25_score": matches_fmt[0]["bm25_score"] if matches_fmt else 0.0,
                "phrase_overlap": matches_fmt[0]["phrase_overlap"] if matches_fmt else 0.0,
                "threshold": self.threshold,
                "score_semantics": "ranking_score in [0, 1] (not a calibrated probability)",
                "level": level,
                "intent": intent_info.get("intent", "general"),
                "errors_mentioned": intent_info.get("errors_mentioned", []),
                "typo_corrections": typo_corrections,
                "exact_topic_match": bool(result.get("exact_topic_match")) if response_mode == "retrieval" else False,
                "context_used": ctx["context_used"],
                "resolved_from": ctx["resolved_from"],
                "effective_query": effective_query if ctx["context_used"] else None,
                "code_analysis": code_analysis,
                "matched_question": record["question"],
                "topic": topic,
                "category": record["category"],
                "subcategory": record.get("subcategory"),
                "difficulty": record["difficulty"],
                "python_version": record.get("python_version"),
                "code_example": record.get("code_example", ""),
                "expected_output": record.get("expected_output", ""),
                "code_explanation": record.get("code_explanation", ""),
                "code_validation": record.get("code_validation", "syntax_verified"),
                "quality_status": record.get("quality_status", "verified"),
                "comparison_table": record.get("comparison_table"),
                "time_complexity": record.get("time_complexity"),
                "common_mistakes": record.get("common_mistakes", []),
                "prerequisites": prereqs,
                "related_entries": related_entries,
                "source": record.get("source"),
                "record_id": record["id"],
                "source_id": record["id"],
                "matches": matches_fmt,
                "related_topics": record.get("related_topics", []),
                "follow_up_suggestions": follow_ups,
                "latency_ms": round((time.perf_counter() - started) * 1000, 3),
            }

        self._save_conversation(conv_id, question, payload)
        return payload

    def _save_conversation(self, conversation_id: str, question: str, payload: dict) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self.conv_store._lock:
            conversations = self.conv_store.read_list()
            found = next((item for item in conversations if item["id"] == conversation_id), None)
            if found is None:
                found = {
                    "id": conversation_id,
                    "title": question[:64],
                    "created_at": now,
                    "updated_at": now,
                    "messages": [],
                }
                conversations.insert(0, found)
            else:
                # Duplicate-turn guard (same user prompt submitted twice within 1 second)
                msgs = found.get("messages", [])
                if len(msgs) >= 2 and msgs[-2].get("role") == "user" and msgs[-2].get("content") == question:
                    prev_ts = msgs[-2].get("timestamp", "")
                    if prev_ts[:19] == now[:19]:
                        return
                conversations.remove(found)
                conversations.insert(0, found)
            found["updated_at"] = now
            found["messages"].append({"role": "user", "content": question, "timestamp": now})
            # Persist compact response metadata without huge nested copies
            compact_resp = {
                k: v for k, v in payload.items()
                if k not in ("code_analysis",) or v is not None
            }
            found["messages"].append({
                "role": "assistant",
                "content": payload["answer"],
                "response": compact_resp,
                "timestamp": now,
            })
            if len(found["messages"]) > MAX_MESSAGES_PER_CONVERSATION:
                found["messages"] = found["messages"][-MAX_MESSAGES_PER_CONVERSATION:]
            self.conv_store.write_list(conversations)

    def list_conversations(self, search: str | None = None) -> list[dict]:
        items = self.conv_store.read_list()
        if search:
            needle = search.lower()
            items = [
                c for c in items
                if needle in c.get("title", "").lower()
                or any(needle in str(m.get("content", "")).lower() for m in c.get("messages", []))
            ]
        return items

    def get_conversation(self, conversation_id: str) -> dict | None:
        return next((item for item in self.conv_store.read_list() if item["id"] == conversation_id), None)

    def delete_conversation(self, conversation_id: str) -> bool:
        with self.conv_store._lock:
            items = self.conv_store.read_list()
            new_items = [item for item in items if item["id"] != conversation_id]
            deleted = len(new_items) != len(items)
            if deleted:
                self.conv_store.write_list(new_items)
            return deleted

    def save_feedback(self, data: dict) -> dict:
        entry = {
            **data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "note": "Stored locally only — does not auto-modify KB or model.",
        }
        self.feedback_store.append_capped(entry)
        return {"saved": True}

    def feedback_stats(self) -> dict:
        items = self.feedback_store.read_list()
        helpful = sum(1 for x in items if x.get("helpful") is True)
        not_helpful = sum(1 for x in items if x.get("helpful") is False)
        return {
            "total": len(items),
            "helpful": helpful,
            "not_helpful": not_helpful,
            "helpful_rate": round(helpful / len(items), 4) if items else None,
        }

    def analyze_code_snippet(self, code: str) -> dict:
        result = analyze_code(code)
        # Attach matching KB entry titles to any findings
        for f in result.get("findings", []):
            rid = f.get("related_id")
            if rid and rid in self._id_map:
                f["related_question"] = self._id_map[rid]["question"]
        return result

    def get_curriculum(self) -> dict:
        cats = []
        for cat in self.taxonomy.get("categories", []):
            entries = [r for r in self.records if r["category"] == cat["name"]]
            cats.append({
                **cat,
                "count": len(entries),
                "topics": [
                    {
                        "id": r["id"],
                        "topic": r.get("topic") or r["question"],
                        "question": r["question"],
                        "subcategory": r.get("subcategory"),
                        "difficulty": r["difficulty"],
                        "short_answer": r.get("short_answer") or r["answer"],
                        "prerequisites": r.get("prerequisites", []),
                        "related_ids": r.get("related_ids", []),
                        "quality_status": r.get("quality_status", "verified"),
                        "has_code": bool(r.get("code_example")),
                    }
                    for r in entries
                ],
            })
        return {"version": self.taxonomy.get("version", "2.0.0"), "categories": cats}

    def get_glossary(self, search: str | None = None) -> dict:
        items = []
        needle = search.lower().strip() if search else ""
        for r in self.records:
            term = r.get("topic") or r["question"].rstrip("?")
            defn = r.get("short_answer") or r["answer"]
            if needle and needle not in term.lower() and needle not in defn.lower() and needle not in r["category"].lower():
                continue
            items.append({
                "id": r["id"],
                "term": term,
                "definition": defn,
                "category": r["category"],
                "difficulty": r["difficulty"],
                "question": r["question"],
            })
        items.sort(key=lambda x: x["term"].lower())
        return {"count": len(items), "items": items}

    def get_practice(self, mode: str = "flashcards", category: str | None = None, limit: int = 10) -> dict:
        pool = [r for r in self.records if r.get("quality_status") == "verified"]
        if category:
            pool = [r for r in pool if r["category"].lower() == category.lower()]

        rng = random.Random(42)  # deterministic order unless shuffled on client
        if mode == "output":
            pool = [
                r for r in pool
                if r.get("code_validation") == "executed_verified"
                and r.get("code_example", "").strip()
                and r.get("expected_output", "").strip()
                and "..." not in r.get("expected_output", "")
                and "<" not in r.get("expected_output", "")
                and "or similar" not in r.get("expected_output", "").lower()
            ]
            chosen = pool[:limit]
            return {
                "mode": "output",
                "count": len(chosen),
                "items": [
                    {
                        "id": r["id"],
                        "topic": r.get("topic") or r["question"],
                        "category": r["category"],
                        "difficulty": r["difficulty"],
                        "code": r["code_example"],
                        "expected_output": r["expected_output"],
                        "explanation": r.get("short_answer") or r["answer"],
                    }
                    for r in chosen
                ],
            }

        if mode == "quiz":
            all_verified = [r for r in self.records if r.get("quality_status") == "verified" and r.get("short_answer")]
            chosen = pool[:limit]
            questions = []
            for r in chosen:
                distractors = [x for x in all_verified if x["id"] != r["id"] and x["category"] == r["category"]]
                if len(distractors) < 3:
                    distractors = [x for x in all_verified if x["id"] != r["id"]]
                picks = rng.sample(distractors, min(3, len(distractors)))
                options = [{"id": r["id"], "text": r["short_answer"]}] + [
                    {"id": p["id"], "text": p["short_answer"]} for p in picks
                ]
                rng.shuffle(options)
                questions.append({
                    "id": r["id"],
                    "question": r["question"],
                    "category": r["category"],
                    "difficulty": r["difficulty"],
                    "options": options,
                    "correct_id": r["id"],
                    "explanation": r.get("explanation") or r.get("short_answer"),
                })
            return {"mode": "quiz", "count": len(questions), "items": questions}

        # flashcards
        chosen = pool[:limit]
        return {
            "mode": "flashcards",
            "count": len(chosen),
            "items": [
                {
                    "id": r["id"],
                    "front": r["question"],
                    "back": r.get("short_answer") or r["answer"],
                    "category": r["category"],
                    "difficulty": r["difficulty"],
                    "code_example": r.get("code_example", ""),
                }
                for r in chosen
            ],
        }

    def analytics(self) -> dict:
        cat_counts = dict(sorted(Counter(r["category"] for r in self.records).items()))
        diff_counts = dict(Counter(r["difficulty"] for r in self.records))
        origin_counts = dict(Counter(r.get("content_origin", "unknown") for r in self.records))
        quality_counts = dict(Counter(r.get("quality_status", "unknown") for r in self.records))
        code_val_counts = dict(Counter(r.get("code_validation", "unknown") for r in self.records))
        kb_audit = json.loads(KB_AUDIT_PATH.read_text(encoding="utf-8")) if KB_AUDIT_PATH.exists() else None
        code_val = json.loads(CODE_VALIDATION_PATH.read_text(encoding="utf-8")) if CODE_VALIDATION_PATH.exists() else None
        return {
            "entry_count": len(self.records),
            "category_counts": cat_counts,
            "difficulty_counts": diff_counts,
            "origin_counts": origin_counts,
            "quality_counts": quality_counts,
            "code_validation_counts": code_val_counts,
            "threshold": self.threshold,
            "retrieval_mode": self.retrieval_mode,
            "feedback_stats": self.feedback_stats(),
            "conversation_count": len(self.conv_store.read_list()),
            "deprecated_scaffolding_removed": 325,
            "artifact_fresh": bool(self.freshness.get("fresh")),
            "kb_audit_summary": {
                "placeholders": kb_audit.get("placeholder_count", 0),
                "exact_dups": len(kb_audit.get("exact_duplicate_questions", [])),
                "near_dups": len(kb_audit.get("near_duplicate_pairs", [])),
                "dangling_refs": kb_audit.get("dangling_refs_count", 0),
            } if kb_audit else None,
            "code_validation_summary": {
                "syntax_errors": code_val.get("syntax_error_count", 0),
                "exec_failures": code_val.get("exec_failure_count", 0),
            } if code_val else None,
        }

    def evaluation(self) -> dict:
        current = json.loads(EVAL_SUMMARY_PATH.read_text(encoding="utf-8")) if EVAL_SUMMARY_PATH.exists() else None
        baseline = json.loads(BASELINE_EVAL_PATH.read_text(encoding="utf-8")) if BASELINE_EVAL_PATH.exists() else None
        comparison = json.loads(METHOD_COMPARISON_PATH.read_text(encoding="utf-8")) if METHOD_COMPARISON_PATH.exists() else None
        return {
            "available": current is not None,
            "current": current,
            "historical_synthetic_baseline": baseline,
            "method_comparison": {
                "chosen_mode": comparison.get("chosen_mode"),
                "modes": comparison.get("modes"),
            } if comparison else None,
            "note": "Historical baseline used synthetic templated prompts over 507 entries (incl. 325 templates). Current evaluation uses hand-authored realistic prompts (paraphrases, typos, Hinglish, code, errors, OOD, unsupported tech).",
        }
