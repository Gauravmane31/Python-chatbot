# Final Manual Actions

Only actions that require your local environment, internet access, or human judgment:

## 1. Install Frontend Dependencies, Run Vitest, and Rebuild `dist/`

`frontend/node_modules` was not present in the offline sandbox, so the upgraded React/TypeScript files need to be compiled and tested locally:

```bash
cd Personal-Python-Chatbot/frontend
npm install
npm test
npm run build
```

## 2. Interactive Browser Verification (Playwright Not Installed)

Start both servers:

```bash
# Terminal 1
cd Personal-Python-Chatbot
.venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8001

# Terminal 2
cd Personal-Python-Chatbot/frontend
npm run dev
```

Verify in `http://127.0.0.1:5174`:
1. Sidebar shows **Backend connected · 245 entries · Fresh index**.
2. Toggle Beginner / Intermediate / Advanced levels and ask `"What is a Python list?"`.
3. Ask follow-up `"What about tuples?"` and confirm the **Context used** banner appears.
4. Paste `def add(x, items=[]): items.append(x)` and verify **Static AST Code Analysis** flags `mutable-default-arg`.
5. Ask `"What is the capital of France?"` and `"How do React hooks work?"` — verify polite fallback.
6. Test **Learning Path** → click **Ask in Chat** on any topic and confirm it routes directly into Chat.
7. Test **Practice & Glossary** (Flashcards, Quiz, Output Drill, Glossary search).
8. Test **Knowledge Explorer** filters + detail drawer.
9. Test **History** search, date grouping, **Resume in Chat**, and inline Delete confirmation.
10. Test **Analytics** honest separation between realistic test and legacy synthetic baseline.
11. Test light/dark theme persistence and narrow mobile viewport drawer.

## 3. Human Content Review

- Review the **20 third-party library entries** marked `quality_status: "needs_review"` (filterable in Knowledge Explorer) for version accuracy against your target library versions (NumPy, Pandas, Matplotlib, SciPy, scikit-learn, PyTorch/TensorFlow, FastAPI, Flask, pytest).
- Optionally enrich the 77 legacy entries that lack an explicit `expected_output` field.
- Note: `requirements.txt` does not include `streamlit`; install `streamlit` manually only if you want to run the legacy archived `app.py` / `archive/app_streamlit.py`.

## 4. Optional Future Decision: Local Semantic Embeddings

If you want higher recall on very distant conceptual paraphrases (currently `61.1%` Top-1 / `80.6%` Top-3 on the `paraphrase` slice), decide whether adding a local embedding model (e.g., `sentence-transformers/all-MiniLM-L6-v2`, ~90 MB download) is worth the added dependency and RAM footprint.
