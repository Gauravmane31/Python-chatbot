"""KB content hashing and model-artifact freshness verification."""

from __future__ import annotations
import hashlib
import json
from pathlib import Path


def compute_file_sha256(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_artifact_freshness(kb_path: str | Path, metadata_path: str | Path, vectorizer_path: str | Path) -> dict:
    kb_path = Path(kb_path)
    metadata_path = Path(metadata_path)
    vectorizer_path = Path(vectorizer_path)
    if not kb_path.exists():
        return {"fresh": False, "reason": "knowledge_base_missing"}
    if not metadata_path.exists() or not vectorizer_path.exists():
        return {"fresh": False, "reason": "model_artifact_missing"}
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    current_hash = compute_file_sha256(kb_path)
    stored_hash = metadata.get("kb_sha256")
    if stored_hash is None:
        return {"fresh": False, "reason": "missing_kb_hash_in_metadata", "current_sha256": current_hash}
    if stored_hash != current_hash:
        return {
            "fresh": False,
            "reason": "kb_changed_since_training",
            "stored_sha256": stored_hash,
            "current_sha256": current_hash,
        }
    return {"fresh": True, "reason": "ok", "kb_sha256": current_hash}
