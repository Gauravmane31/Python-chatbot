"""Validate Python code examples in data/knowledge_base.json.

Performs:
1. AST syntax parsing for every non-shell code example.
2. Safe, isolated subprocess execution (python -I, stripped env, temp cwd, 2s timeout,
   no network/project access) ONLY for self-contained stdlib snippets without side-effect
   risks (no open/input/socket/urllib/subprocess/os.remove/rmtree/multiprocessing.Pool).
3. Updates `code_validation` honestly and writes reports/code_validation_report.json.
"""

from __future__ import annotations
import ast
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KB_PATH = ROOT / "data" / "knowledge_base.json"
REPORT_PATH = ROOT / "reports" / "code_validation_report.json"

SKIP_EXEC_TOKENS = (
    "input(", "open(", "socket", "urllib", "requests", "subprocess",
    "os.remove", "os.unlink", "shutil.rmtree", "sqlite3.connect('", "Pool(",
    "pandas", "numpy", "matplotlib", "sklearn", "torch", "tensorflow",
    "fastapi", "flask", "pydantic", "pytest", "breakpoint()", "csv.DictReader",
    "json.dump(data", "with open", "import numpy", "import pandas",
    "import matplotlib", "from sklearn", "import scipy", "import torch",
    "import tensorflow", "from fastapi", "from flask", "from pydantic",
    "import pytest", "import pickle",
)

DEPRECATED_PATTERNS = [
    ("datetime.utcnow", "Use datetime.now(timezone.utc) instead."),
    ("collections.Iterable", "Use collections.abc.Iterable instead."),
    ("assertEquals", "Use assertEqual instead."),
]


def _is_safe_to_run(code: str) -> bool:
    for tok in SKIP_EXEC_TOKENS:
        if tok in code:
            return False
    return True


def _run_isolated(code: str) -> tuple[bool, str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "snippet.py"
        script.write_text(code, encoding="utf-8")
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(script)],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
                timeout=2.0,
            )
            return proc.returncode == 0, proc.stdout.strip(), proc.stderr.strip()
        except subprocess.TimeoutExpired:
            return False, "", "Timeout (>2s)"


def main(update_kb: bool = True) -> None:
    records = json.loads(KB_PATH.read_text(encoding="utf-8"))
    results = []
    syntax_errors = []
    exec_failures = []
    deprecated_hits = []
    counts = Counter()

    for r in records:
        rid = r["id"]
        code = r.get("code_example", "") or ""
        current_tag = r.get("code_validation", "pending")

        if not code.strip():
            status = "no_code"
        elif current_tag in ("shell_command", "non_runnable_example"):
            # Still check AST if it has python lines
            try:
                ast.parse(code)
                status = current_tag
            except SyntaxError as exc:
                status = "syntax_error"
                syntax_errors.append({"id": rid, "error": str(exc)})
        else:
            try:
                ast.parse(code)
            except SyntaxError as exc:
                status = "syntax_error"
                syntax_errors.append({"id": rid, "error": str(exc)})
                counts[status] += 1
                results.append({"id": rid, "status": status, "error": str(exc)})
                if update_kb:
                    r["code_validation"] = status
                continue

            for pat, msg in DEPRECATED_PATTERNS:
                if pat in code:
                    deprecated_hits.append({"id": rid, "pattern": pat, "suggestion": msg})

            if _is_safe_to_run(code):
                ok, stdout, stderr = _run_isolated(code)
                if ok:
                    status = "executed_verified"
                    results.append({
                        "id": rid, "status": status,
                        "stdout_preview": stdout[:200],
                        "had_expected_output": bool(r.get("expected_output", "").strip()),
                    })
                else:
                    status = "exec_error"
                    exec_failures.append({"id": rid, "stderr": stderr[:240], "code_preview": code[:160]})
                    results.append({"id": rid, "status": status, "stderr": stderr[:240]})
            else:
                status = "syntax_verified"
                results.append({"id": rid, "status": status})

        counts[status] += 1
        if update_kb:
            r["code_validation"] = status

    if update_kb:
        KB_PATH.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    report = {
        "total_entries": len(records),
        "counts": dict(counts),
        "syntax_error_count": len(syntax_errors),
        "syntax_errors": syntax_errors,
        "exec_failure_count": len(exec_failures),
        "exec_failures": exec_failures,
        "deprecated_pattern_hits": deprecated_hits,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({
        "total_entries": report["total_entries"],
        "counts": report["counts"],
        "syntax_errors": report["syntax_error_count"],
        "exec_failures": report["exec_failure_count"],
        "deprecated_hits": len(deprecated_hits),
    }, indent=2))
    if syntax_errors:
        print("SYNTAX ERRORS:", syntax_errors)
    if exec_failures:
        print("EXEC FAILURES:", exec_failures[:10])


if __name__ == "__main__":
    main()
