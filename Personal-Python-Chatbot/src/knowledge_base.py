import json
from pathlib import Path


def load_knowledge_base(path: str | Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Knowledge base not found: {path}")
    try:
        with path.open("r", encoding="utf-8") as handle:
            records = json.load(handle)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in knowledge base: {exc}") from exc
    if not isinstance(records, list):
        raise ValueError("Knowledge base JSON must contain a list")

    ids = [record.get("id") for record in records]
    if any(not record_id for record_id in ids):
        raise ValueError("Every knowledge-base record needs an id")
    if len(ids) != len(set(ids)):
        raise ValueError("Knowledge-base ids must be unique")
    required = {"id", "category", "question", "answer", "keywords", "related_questions", "difficulty"}
    for record in records:
        missing = required - record.keys()
        if missing:
            raise ValueError(f"Record {record.get('id')} is missing: {sorted(missing)}")
    return records
