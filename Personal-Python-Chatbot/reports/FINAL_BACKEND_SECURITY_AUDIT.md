# Final Backend & Security Audit

## API Validation & Error Handling

- Strict Pydantic v2 schemas (`backend/app/schemas.py`): length limits on `question` (1–2000), `conversation_id` (≤64), `code` (1–8000), `reason` (≤500), and literal enum validation on `level`.
- Whitespace-only chat questions rejected with HTTP `422`.
- Path traversal / unsafe conversation IDs rejected via `SAFE_ID_RE` (`^[a-zA-Z0-9_-]{1,64}$`) with HTTP `400`.
- Missing resources return HTTP `404` (`/api/knowledge/{id}`, `/api/conversations/{id}` GET & DELETE).
- Payload size middleware enforces `PPC_MAX_REQUEST_BYTES` (default 64 KB) returning HTTP `413`.

## Security Headers & CORS

- Middleware adds:
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`
- CORS restricted to configured local origins (`localhost`/`127.0.0.1` ports `5173`/`5174`, overridable via `PPC_ALLOWED_ORIGINS`) and methods `GET, POST, DELETE, OPTIONS`.
- **No arbitrary user code execution**: `/api/analyze-code` and chat code analysis use `ast.parse()` statically only — user code is never executed inside the FastAPI process.
- No secrets or API keys required or logged.

## Storage Integrity (`backend/app/storage.py`)

- `JsonStore` uses `threading.RLock()` + **atomic writes** (`tempfile.mkstemp` in same directory → `json.dump` → `flush` + `os.fsync` → `os.replace`).
- On JSON corruption, the damaged file is backed up to `.corrupt-<timestamp>.bak` instead of crashing or silently losing evidence.
- **Retention caps**: `MAX_CONVERSATIONS=200`, `MAX_MESSAGES_PER_CONVERSATION=200`, `MAX_FEEDBACK_ENTRIES=5000`.
- **Duplicate-turn guard**: Prevents identical consecutive user turns within the same second.
- Feedback is strictly append-only local JSON and **never** automatically mutates the KB or model.

## Test Coverage

- `backend/app/tests/test_api.py`: **15 FastAPI tests** passing (health, readiness, freshness, model info, chat levels, contextual follow-up, OOD & unsupported-tech fallback, AST code analysis, validation & traversal rejection, KB filters/404, curriculum/glossary/practice, analytics/evaluation, feedback stats, conversation 404, security headers).
- Total Python suite: **38 passed** in `3.79s`.
