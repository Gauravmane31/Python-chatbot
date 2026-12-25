import json
from pathlib import Path


def append_feedback(path: str | Path, entry: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    feedback = []
    if path.exists():
        try:
            feedback = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(feedback, list):
                feedback = []
        except json.JSONDecodeError:
            feedback = []
    feedback.append(entry)
    path.write_text(json.dumps(feedback, indent=2), encoding="utf-8")
