"""Atomic, thread-safe JSON storage for conversations and feedback."""

from __future__ import annotations
import json
import logging
import os
import re
import shutil
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

logger = logging.getLogger(__name__)
SAFE_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def _atomic_write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(str(tmp_path), str(path))
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


class JsonStore:
    """Thread-safe JSON list store with atomic writes, corruption backup, and retention caps."""

    def __init__(self, path: Path, max_items: int = 200):
        self.path = path
        self.max_items = max_items
        self._lock = threading.RLock()

    def read_list(self) -> list[dict]:
        with self._lock:
            if not self.path.exists():
                return []
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                return raw if isinstance(raw, list) else []
            except (json.JSONDecodeError, OSError) as exc:
                backup = self.path.with_suffix(f".corrupt-{int(datetime.now(timezone.utc).timestamp())}.bak")
                try:
                    shutil.copy2(self.path, backup)
                    logger.error("Corrupted JSON at %s backed up to %s: %s", self.path, backup, exc)
                except OSError:
                    logger.error("Corrupted JSON at %s could not be backed up: %s", self.path, exc)
                return []

    def write_list(self, items: list[dict]) -> None:
        with self._lock:
            _atomic_write_json(self.path, items[: self.max_items])

    def append_capped(self, entry: dict) -> None:
        with self._lock:
            items = self.read_list()
            items.append(entry)
            if len(items) > self.max_items:
                items = items[-self.max_items:]
            _atomic_write_json(self.path, items)


def validate_conversation_id(conversation_id: str | None) -> str:
    if conversation_id is None:
        return str(uuid4())
    cleaned = conversation_id.strip()
    if not SAFE_ID_RE.match(cleaned):
        raise ValueError("Invalid conversation_id format")
    return cleaned
