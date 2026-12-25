"""Regression tests for v3.1 retrieval quality hardening."""

import json
from fastapi.testclient import TestClient

from backend.app.main import app
from src.config import KNOWLEDGE_BASE_PATH, METADATA_PATH, VECTORIZER_PATH
from src.knowledge_base import load_knowledge_base
from src.preprocessing import content_tokens, expand_query_with_corrections, normalize_text
from src.retriever import Retriever

client = TestClient(app)


def _get_retriever() -> Retriever:
    kb = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return Retriever(kb, VECTORIZER_PATH, meta["threshold"])


def test_conservative_typo_and_punctuation_handling():
    q, corr = expand_query_with_corrections("what is python lsit")
    assert q == "what is python list"
    assert ("lsit", "list") in corr

    q2, corr2 = expand_query_with_corrections("waht is python")
    assert q2 == "what is python"
    assert ("waht", "what") in corr2

    # Trailing stray quote & punctuation stripped cleanly
    assert normalize_text("what is python'") == "what is python"
    assert normalize_text('explain list"!') == "explain list"
    assert normalize_text("a != b") == "a != b"

    # Code blocks / syntax never rewritten by typo corrector
    snippet = "def add(x, items=[]):\n    items.append(x)"
    expanded, corr_code = expand_query_with_corrections(snippet)
    assert corr_code == []
    assert "items=[]" in expanded

    # Unrelated English words are not overcorrected
    q3, corr3 = expand_query_with_corrections("weather in london today")
    assert q3 == "weather in london today"
    assert corr3 == []


def test_python_kept_when_sole_topic_token():
    assert "python" in content_tokens("python")
    assert "python" in content_tokens("what is python")
    assert "python" in content_tokens("waht is python")
    assert "python" in content_tokens("what is python'")
    # Dropped as generic modifier when another substantive topic word is present
    assert content_tokens("what is python lsit") == ["list"]


def test_confirmed_live_failure_queries_now_succeed():
    ret = _get_retriever()
    cases = [
        ("what is python lsit", "py015"),
        ("waht is python", "py001"),
        ("what is python'", "py001"),
        ("python", "py001"),
        ("What is a Python list?", "py015"),
        ("tuple", "py018"),
        ("list", "py015"),
        ("dictionary", "py021"),
        ("function", "py025"),
        ("loops", "py008"),
        ("pythn", "py001"),
        ("dictonary", "py021"),
        ("functon", "py025"),
        ("tupl", "py018"),
    ]
    for query, expected_id in cases:
        res = ret.retrieve(query, top_k=3)
        assert res["accepted"] is True, f"Rejected: {query!r} -> {res['rejection_reason']} ({res['matches'][0]['score'] if res['matches'] else 0})"
        assert res["matches"][0]["record"]["id"] == expected_id, (
            f"Wrong top-1 for {query!r}: got {res['matches'][0]['record']['id']}, expected {expected_id}"
        )
        assert 0.0 <= res["matches"][0]["score"] <= 1.0


def test_ood_and_unsupported_still_rejected():
    ret = _get_retriever()
    for query in [
        "What is the capital of France?",
        "How do I cook biryani?",
        "Who painted the Mona Lisa?",
        "How do React hooks work?",
        "Spring Boot dependency injection",
        "Kubernetes pod autoscaling",
    ]:
        res = ret.retrieve(query, top_k=3)
        assert res["accepted"] is False, f"False acceptance for OOD query: {query!r}"


def test_code_snippet_uses_code_analysis_mode():
    res = client.post(
        "/api/chat",
        json={"question": "def add(x, items=[]):\n    items.append(x)"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["accepted"] is True
    assert body["response_mode"] == "code_analysis"
    assert body["source_id"] == "py458"
    assert any(f["rule"] == "mutable-default-arg" for f in body["code_analysis"]["findings"])
    # Clean up test conversation
    client.delete(f"/api/conversations/{body['conversation_id']}")
