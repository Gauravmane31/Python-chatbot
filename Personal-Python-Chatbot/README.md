# Personal Python Learning & QA Platform (v3.0)

A **local-first Python tutoring and question-answering platform** built with **React, TypeScript, Vite, FastAPI, hybrid weighted TF-IDF + Okapi BM25, intent detection, conversation context, and deterministic AST static code analysis**. Runs completely locally on CPU with **zero paid APIs or external LLM services**.

## Key Features

- **245 deeply curated entries across 16 canonical categories** (325 hollow template placeholders from the legacy 507-entry KB were removed and archived in `reports/baseline/`).
- **Validated code examples**: `204` executed & verified in isolated subprocesses, `32` AST syntax-verified, `6` conceptual, `3` shell commands — `0` syntax or execution errors.
- **Hybrid bounded retrieval (`[0.0, 1.0]`)**: weighted `word` (1–2 gram) + `char_wb` (3–5 gram) TF-IDF cosine + Okapi BM25 + bounded phrase overlap, with typo/abbreviation/Hinglish normalization and conservative OOD/unsupported-tech rejection.
- **Tutor capabilities**: Beginner / Intermediate / Advanced answer levels, contextual follow-up resolution (`"What about tuples?"`, `"Compare both"`, `"Common mistakes?"`), comparison tables, Big-O complexity, prerequisites, common mistakes, and static AST code analysis (user code is never executed).
- **7 React pages**: Tutor Chat, Learning Path (with local progress tracking & working `?q=`/`?topic=` routing), Practice & Glossary (flashcards, quiz, verified output drills, glossary), Knowledge Explorer, Honest Analytics, History (search, date grouping, resume, delete confirm), and About & Settings.
- **Hardened FastAPI backend**: Pydantic v2 validation, payload size & security headers middleware, SHA-256 artifact freshness checks, and atomic thread-safe JSON storage.

## Realistic Evaluation (Held-Out Test Split, n=93)

Evaluated on a hand-authored, non-templated 163-prompt dataset (`data/realistic_evaluation.json`; validation-only conservative calibration selected `threshold = 0.33`). Legacy synthetic results are kept strictly separate in `reports/baseline/`.

| Metric | Result (`hybrid_tfidf_bm25`) |
|---|---:|
| Top-1 accuracy | **78.08%** (57/73) |
| Top-3 accuracy | **89.04%** (65/73) |
| MRR | **0.8311** |
| nDCG@3 | **0.8464** |
| Fallback recall (OOD + unsupported tech) | **100.0%** (20/20) |
| False acceptance rate | **0.0%** (0/20) |
| Accepted precision | **88.89%** |
| Warm query latency (median / p95) | **2.78 ms / 2.99 ms** |

## Project Structure

```text
Personal-Python-Chatbot/
├── src/                # Preprocessing, intent, AST analyzer, context, vectorizer, retriever, evaluator, freshness
├── backend/app/        # FastAPI app, schemas, atomic JsonStore, ChatService, 15 API tests
├── frontend/           # React 19 + TypeScript + Vite SPA (7 pages, syntax-highlighted CodeBlock)
├── scripts/            # build_kb.py, kb_builder/, audit_kb.py, validate_code.py, build_realistic_eval.py, benchmark.py
├── data/               # knowledge_base.json (245), taxonomy.json (16), realistic_evaluation.json (163), stores
├── models/             # tfidf_vectorizer.pkl, metadata.json (with kb_sha256)
├── reports/            # All 9 FINAL_*.md reports, baseline snapshot, audit/eval/benchmark JSONs & chart
├── tests/              # 23 core & advanced pytest unit tests
├── train.py            # Trains vectorizer, compares 4 retrieval modes, calibrates on validation, evaluates test
└── archive/            # Original Streamlit prototype (preserved)
```

## Quick Start

```bash
# 1. Python setup
cd Personal-Python-Chatbot
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

# 2. Rebuild KB, validate code, audit, and train (already done)
.venv/bin/python scripts/build_kb.py
.venv/bin/python scripts/validate_code.py
.venv/bin/python scripts/audit_kb.py
.venv/bin/python train.py

# 3. Run Python tests (38 passed) & benchmarks
.venv/bin/python -m pytest -q
.venv/bin/python scripts/benchmark.py

# 4. Run Backend (Terminal 1)
.venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8001

# 5. Run Frontend (Terminal 2)
cd frontend
npm install
npm test
npm run build
npm run dev   # http://127.0.0.1:5174
```

API docs: `http://127.0.0.1:8001/docs` · Health: `http://127.0.0.1:8001/api/health` · Readiness: `http://127.0.0.1:8001/api/ready`

## Limitations

- Lexical/hybrid retrieval struggles with very distant paraphrases that share no terminology with the entry (`61.1%` Top-1 on the `paraphrase` slice).
- Ranking scores in `[0.0, 1.0]` are **not** calibrated probabilities.
- User-submitted code is analyzed statically via `ast.parse()` only and never executed.
- 20 third-party library entries are marked `needs_review` for ongoing human verification.
- Feedback is stored locally and never auto-modifies the KB or model.

See `reports/FINAL_PRODUCTION_AUDIT.md` through `reports/FINAL_MANUAL_ACTIONS.md` for full documentation.
