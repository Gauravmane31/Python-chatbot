from src.utils import append_feedback


def test_feedback_save(tmp_path):
    path = tmp_path / "feedback.json"
    append_feedback(path, {"question": "What is a list?", "helpful": True})
    append_feedback(path, {"question": "Explain inheritance", "helpful": False})
    import json
    assert len(json.loads(path.read_text(encoding="utf-8"))) == 2
