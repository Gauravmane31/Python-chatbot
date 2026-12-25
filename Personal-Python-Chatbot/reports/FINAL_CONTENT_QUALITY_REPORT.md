# Final Content Quality Report

## Automated Code-Example Validation (`scripts/validate_code.py`)

Every code example in `data/knowledge_base.json` (245 entries) was checked with `ast.parse()` and deprecated-pattern scanning. Self-contained stdlib examples without side effects were executed inside isolated subprocesses (`python3 -I`, stripped environment, temporary working directory, `2.0s` timeout).

| Status | Count | Meaning |
|---|---:|---|
| `executed_verified` | **204** | Parsed cleanly AND executed with exit code 0 in isolated subprocess |
| `syntax_verified` | **32** | Parsed cleanly via `ast.parse()`, skipped execution (I/O, third-party libs, multiprocessing, etc.) |
| `non_runnable_example` | **6** | Conceptual/package-layout examples intentionally marked non-runnable |
| `shell_command` | **3** | Terminal commands (`venv`, `pip`, `ruff`/`mypy`) |
| `syntax_error` | **0** | Fixed `py066`, `py487`, `py500` |
| `exec_error` | **0** | Fixed all 23 legacy snippets missing variable definitions |
| Deprecated patterns | **0** | No `datetime.utcnow`, `collections.Iterable`, or `assertEquals` |

## Technical Source Metadata

- **245 / 245** entries carry structured `source` metadata (`name`, `url`, `version`), pointing to official Python 3.12+, NumPy, Pandas, Matplotlib, SciPy, scikit-learn, PyTorch, TensorFlow, FastAPI, Flask, Pydantic, pytest, PEP 8, and MDN HTTP documentation.
- Core Python explanations are original and version-aware (`Python 3.10+` noted for `match-case`, `Python 3.11+` for `tomllib`, `Python 3.8+` for `:=`).

## Human-Review Requirements

- **20 entries** covering fast-moving third-party ecosystems are explicitly tagged `quality_status: "needs_review"` rather than falsely marked verified.
- Entries whose `expected_output` was inherited from legacy `py001`–`py120` or is empty (`77` entries) should be reviewed and populated during ongoing curation.
- No external human annotation was fabricated.
