import json
import pytest

from src.config import KNOWLEDGE_BASE_PATH
from src.knowledge_base import load_knowledge_base


def test_load_knowledge_base():
    records = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    assert len(records) >= 120


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_knowledge_base(tmp_path / "missing.json")


def test_invalid_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{bad", encoding="utf-8")
    with pytest.raises(ValueError):
        load_knowledge_base(path)


def test_duplicate_ids(tmp_path):
    path = tmp_path / "duplicates.json"
    record = {
        "id": "x", "category": "Test", "question": "q", "answer": "a",
        "keywords": [], "related_questions": [], "difficulty": "Beginner",
    }
    path.write_text(json.dumps([record, record]), encoding="utf-8")
    with pytest.raises(ValueError):
        load_knowledge_base(path)
