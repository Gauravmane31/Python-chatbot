"""Tests for intent detection, code analysis, conversation context, freshness, and upgraded retrieval."""

import json
from pathlib import Path

from src.code_analyzer import analyze_code
from src.config import KNOWLEDGE_BASE_PATH, METADATA_PATH, VECTORIZER_PATH
from src.context import resolve_context
from src.freshness import check_artifact_freshness
from src.intent import detect_intent
from src.knowledge_base import load_knowledge_base
from src.retriever import Retriever


def test_intent_detection_variants():
    assert detect_intent("What is a Python list?")["intent"] == "definition"
    assert detect_intent("list vs tuple")["intent"] == "comparison"
    assert detect_intent("time complexity of binary search")["intent"] == "complexity"
    err = detect_intent("AttributeError: 'NoneType' object has no attribute 'append'")
    assert err["intent"] == "error_explanation"
    assert "AttributeError" in err["errors_mentioned"]
    assert detect_intent("How to build React hooks?")["is_unsupported_tech"] is True
    assert detect_intent("What is the capital of France?")["is_non_tech_ood"] is True


def test_code_analyzer_detects_pitfalls_and_syntax_errors():
    res = analyze_code("def f(x=[]):\n    try:\n        return x == None\n    except:\n        pass\n")
    assert res["valid_syntax"] is True
    rules = {f["rule"] for f in res["findings"]}
    assert "mutable-default-arg" in rules
    assert "bare-except" in rules
    assert "eq-none" in rules

    bad = analyze_code("if True print(1)")
    assert bad["valid_syntax"] is False
    assert bad["findings"][0]["rule"] == "syntax-error"


def test_context_resolver_followups():
    msgs = [
        {"role": "user", "content": "What is a list?"},
        {"role": "assistant", "response": {"accepted": True, "topic": "Python lists", "matched_question": "What is a Python list?"}},
    ]
    r1 = resolve_context("What about tuples?", msgs)
    assert r1["context_used"] is True
    assert "tuples" in r1["effective_query"].lower()

    r2 = resolve_context("Common mistakes?", msgs)
    assert r2["context_used"] is True
    assert "Python lists" in r2["effective_query"]

    msgs.extend([
        {"role": "user", "content": "What about tuples?"},
        {"role": "assistant", "response": {"accepted": True, "topic": "Python tuples", "matched_question": "What is a tuple in Python?"}},
    ])
    r3 = resolve_context("Compare both", msgs)
    assert r3["context_used"] is True
    assert "Python lists" in r3["effective_query"] and "Python tuples" in r3["effective_query"]


def test_scores_are_strictly_bounded():
    records = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    retriever = Retriever(records, VECTORIZER_PATH, meta["threshold"])
    for q in [
        "What is a Python list?",
        "list vs tuple vs set vs dict",
        "decorater",
        "AttributeError NoneType",
        "python me list aur tuple me kya farak hai",
        "How do I cook biryani?",
        "Kubernetes pod autoscaling",
    ]:
        res = retriever.retrieve(q, top_k=3)
        for m in res["matches"]:
            assert 0.0 <= m["score"] <= 1.0, f"Unbounded score {m['score']} for {q}"
            assert 0.0 <= m["raw_tfidf"] <= 1.0


def test_unsupported_and_ood_rejected():
    records = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    retriever = Retriever(records, VECTORIZER_PATH, meta["threshold"])
    assert retriever.retrieve("What is the capital of Japan?")["accepted"] is False
    assert retriever.retrieve("How do React useEffect hooks work?")["accepted"] is False


def test_category_filter_works():
    records = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    retriever = Retriever(records, VECTORIZER_PATH, meta["threshold"])
    res = retriever.retrieve("error", top_k=3, category_filter="Exceptions & Debugging")
    assert all(m["record"]["category"] == "Exceptions & Debugging" for m in res["matches"])


def test_artifact_freshness_matches_current_kb():
    fresh = check_artifact_freshness(KNOWLEDGE_BASE_PATH, METADATA_PATH, VECTORIZER_PATH)
    assert fresh["fresh"] is True, f"Artifacts stale: {fresh}"
