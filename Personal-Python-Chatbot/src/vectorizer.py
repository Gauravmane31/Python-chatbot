"""Hybrid weighted TF-IDF vectorizer + BM25 index builder and serialization."""

from __future__ import annotations
import json
import math
import pickle
from collections import Counter
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion

from .freshness import compute_file_sha256
from .preprocessing import content_tokens, expand_query, normalize_text


def build_representations(records: list[dict]) -> list[str]:
    """Build weighted retrieval representations prioritizing question, topic, and phrasings."""
    representations = []
    for record in records:
        question = record.get("question", "")
        topic = record.get("topic", "")
        alt = " ".join(record.get("alternative_phrasings", []))
        related = " ".join(record.get("related_questions", []))
        keywords = " ".join(str(k) for k in record.get("keywords", []))
        subcat = record.get("subcategory", "")
        category = record.get("category", "")
        short_answer = record.get("short_answer", "")
        # Weighted repetition: strong weight on canonical question/topic/phrasings,
        # plus 1x short_answer so conceptual paraphrases match domain vocabulary.
        parts = [
            question, question,
            topic, topic,
            alt,
            related,
            keywords,
            short_answer,
            subcat,
            category,
        ]
        representations.append(expand_query(" ".join(p for p in parts if p)))
    return representations


class BM25Index:
    """Lightweight Okapi BM25 scorer over informative Python tokens."""

    def __init__(self, tokenized_docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.n_docs = len(tokenized_docs)
        self.doc_lens = [len(d) for d in tokenized_docs]
        self.avg_dl = (sum(self.doc_lens) / self.n_docs) if self.n_docs else 1.0
        self.doc_freqs: list[Counter] = [Counter(d) for d in tokenized_docs]
        df: Counter = Counter()
        for freq in self.doc_freqs:
            for term in freq:
                df[term] += 1
        self.idf: dict[str, float] = {
            term: math.log((self.n_docs - count + 0.5) / (count + 0.5) + 1.0)
            for term, count in df.items()
        }

    def score_query(self, query: str) -> list[float]:
        q_tokens = content_tokens(query)
        if not q_tokens or self.n_docs == 0:
            return [0.0] * self.n_docs
        scores = [0.0] * self.n_docs
        for term in q_tokens:
            idf = self.idf.get(term, 0.0)
            if idf == 0.0:
                continue
            for i, freq in enumerate(self.doc_freqs):
                tf = freq.get(term, 0)
                if tf == 0:
                    continue
                dl = self.doc_lens[i]
                denom = tf + self.k1 * (1.0 - self.b + self.b * dl / max(self.avg_dl, 1e-6))
                scores[i] += idf * (tf * (self.k1 + 1.0)) / denom
        return scores


def fit_vectorizer(records: list[dict]) -> tuple[FeatureUnion, object]:
    """Fit hybrid word (1-2 gram) + char_wb (3-5 gram) TF-IDF FeatureUnion."""
    vectorizer = FeatureUnion([
        ("word", TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            lowercase=True,
            sublinear_tf=True,
            min_df=1,
            max_features=30000,
            token_pattern=r"(?u)(?:\*\*\w+|\*\w+|\b\w[\w._-]*\b|==|!=|:=|//|\*\*)",
            preprocessor=normalize_text,
        )),
        ("char", TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            lowercase=True,
            sublinear_tf=True,
            min_df=1,
            max_features=30000,
            preprocessor=normalize_text,
        )),
    ], transformer_weights={"word": 1.15, "char": 0.85})
    matrix = vectorizer.fit_transform(build_representations(records))
    return vectorizer, matrix


def save_model(
    vectorizer: FeatureUnion,
    records: list[dict],
    vectorizer_path: str | Path,
    metadata_path: str | Path,
    threshold: float,
    kb_path: str | Path | None = None,
    weights: dict | None = None,
    retrieval_mode: str = "hybrid_tfidf_bm25",
) -> None:
    vectorizer_path = Path(vectorizer_path)
    metadata_path = Path(metadata_path)
    vectorizer_path.parent.mkdir(parents=True, exist_ok=True)
    with vectorizer_path.open("wb") as handle:
        pickle.dump(vectorizer, handle)

    kb_sha = compute_file_sha256(kb_path) if kb_path and Path(kb_path).exists() else None
    metadata = {
        "version": "2.0.0",
        "entry_count": len(records),
        "threshold": round(float(threshold), 4),
        "retrieval_mode": retrieval_mode,
        "vectorizer": "FeatureUnion(TfidfVectorizer word 1-2, char_wb 3-5) + BM25",
        "word_ngram_range": [1, 2],
        "char_ngram_range": [3, 5],
        "transformer_weights": {"word": 1.15, "char": 0.85},
        "ranking_weights": weights or {"tfidf": 0.55, "bm25": 0.30, "phrase": 0.15},
        "similarity": "cosine + okapi_bm25 + bounded_phrase_overlap",
        "score_range": [0.0, 1.0],
        "score_semantics": "ranking_score (not a calibrated probability)",
        "representation": "2x question + 2x topic + alternative_phrasings + related_questions + keywords + short_answer + subcategory + category",
        "kb_sha256": kb_sha,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def load_vectorizer(path: str | Path):
    with Path(path).open("rb") as handle:
        return pickle.load(handle)
