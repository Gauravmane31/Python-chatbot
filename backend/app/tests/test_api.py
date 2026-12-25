"""Comprehensive FastAPI backend tests."""

from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_root_reports_backend_status():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["health"] == "/api/health"


def test_health_and_readiness():
    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.json()["model_ready"] is True
    assert h.json()["entry_count"] == 245

    r = client.get("/api/ready")
    assert r.status_code == 200
    assert r.json()["ready"] is True
    assert r.json()["artifact_fresh"] is True


def test_model_info():
    res = client.get("/api/model-info")
    assert res.status_code == 200
    body = res.json()
    assert body["score_range"] == [0.0, 1.0]
    assert body["category_count"] == 16


def test_chat_known_question_and_levels():
    for lvl in ("beginner", "intermediate", "advanced"):
        res = client.post("/api/chat", json={"question": "What is a Python list?", "level": lvl})
        assert res.status_code == 200
        body = res.json()
        assert body["accepted"] is True
        assert body["level"] == lvl
        assert 0.0 <= body["score"] <= 1.0
        # clean up test conversation
        client.delete(f"/api/conversations/{body['conversation_id']}")


def test_chat_contextual_followup():
    first = client.post("/api/chat", json={"question": "What is a Python list?"}).json()
    cid = first["conversation_id"]
    follow = client.post("/api/chat", json={"question": "What about tuples?", "conversation_id": cid}).json()
    assert follow["context_used"] is True
    assert follow["accepted"] is True
    assert "tuple" in (follow.get("topic") or "").lower()
    # delete test conversation
    assert client.delete(f"/api/conversations/{cid}").status_code == 200


def test_chat_fallback_ood_and_unsupported():
    ood = client.post("/api/chat", json={"question": "What is the capital of France?"}).json()
    assert ood["accepted"] is False
    assert ood["rejection_reason"] == "out_of_domain"
    client.delete(f"/api/conversations/{ood['conversation_id']}")

    unsup = client.post("/api/chat", json={"question": "How do React useEffect hooks work?"}).json()
    assert unsup["accepted"] is False
    assert unsup["rejection_reason"] == "unsupported_technology"
    client.delete(f"/api/conversations/{unsup['conversation_id']}")


def test_chat_with_code_triggers_ast_analysis():
    res = client.post("/api/chat", json={"question": "Why is this buggy?\ndef add(x, items=[]):\n    items.append(x)\n    return items"}).json()
    assert res["code_analysis"] is not None
    assert any(f["rule"] == "mutable-default-arg" for f in res["code_analysis"]["findings"])
    client.delete(f"/api/conversations/{res['conversation_id']}")


def test_empty_chat_validation():
    assert client.post("/api/chat", json={"question": " "}).status_code == 422
    assert client.post("/api/chat", json={"question": "hi", "conversation_id": "../evil"}).status_code == 400


def test_analyze_code_endpoint():
    res = client.post("/api/analyze-code", json={"code": "x = 1\nif x == None:\n    pass"})
    assert res.status_code == 200
    assert res.json()["valid_syntax"] is True
    assert any(f["rule"] == "eq-none" for f in res.json()["findings"])


def test_knowledge_endpoints():
    cats = client.get("/api/knowledge/categories").json()
    assert len(cats["categories"]) == 16

    filtered = client.get("/api/knowledge", params={"category": "Functions", "difficulty": "Beginner"}).json()
    assert filtered["count"] > 0
    assert all(e["category"] == "Functions" and e["difficulty"] == "Beginner" for e in filtered["entries"])

    detail = client.get("/api/knowledge/py015")
    assert detail.status_code == 200
    assert detail.json()["id"] == "py015"
    assert client.get("/api/knowledge/nonexistent999").status_code == 404


def test_curriculum_glossary_practice():
    curr = client.get("/api/curriculum").json()
    assert len(curr["categories"]) == 16

    gloss = client.get("/api/glossary", params={"search": "decorator"}).json()
    assert gloss["count"] >= 1

    for mode in ("flashcards", "quiz", "output"):
        prac = client.get("/api/practice", params={"mode": mode, "limit": 5})
        assert prac.status_code == 200
        assert prac.json()["mode"] == mode
        assert prac.json()["count"] > 0


def test_analytics_and_evaluation():
    an = client.get("/api/analytics").json()
    assert an["entry_count"] == 245
    assert an["deprecated_scaffolding_removed"] == 325

    ev = client.get("/api/evaluation").json()
    assert ev["available"] is True
    assert ev["current"] is not None
    assert ev["historical_synthetic_baseline"] is not None


def test_feedback_and_stats():
    assert client.post("/api/feedback", json={"question": "test", "helpful": True, "reason": "clear"}).json()["saved"] is True
    st = client.get("/api/feedback/stats")
    assert st.status_code == 200
    assert st.json()["total"] >= 1


def test_conversation_not_found():
    assert client.get("/api/conversations/does-not-exist-123").status_code == 404
    assert client.delete("/api/conversations/does-not-exist-123").status_code == 404


def test_security_headers_present():
    res = client.get("/api/health")
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
