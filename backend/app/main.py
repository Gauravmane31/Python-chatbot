"""FastAPI application for the Personal Python Learning & QA Platform."""

from __future__ import annotations
import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .core import ALLOWED_ORIGINS, MAX_REQUEST_BYTES
from .schemas import ChatRequest, CodeAnalyzeRequest, FeedbackRequest
from .services import ChatService
from .storage import validate_conversation_id

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

service = ChatService()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info(
        "Personal Python Chatbot API started: %d entries, mode=%s, threshold=%.2f, fresh=%s",
        len(service.records), service.retrieval_mode, service.threshold, service.freshness.get("fresh"),
    )
    yield
    logger.info("Personal Python Chatbot API shutting down cleanly.")


app = FastAPI(
    title="Personal Python Learning & QA API",
    version="3.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Accept"],
)


@app.middleware("http")
async def security_and_size_middleware(request: Request, call_next):
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > MAX_REQUEST_BYTES:
                return JSONResponse(status_code=413, content={"detail": "Request payload too large"})
        except ValueError:
            return JSONResponse(status_code=400, content={"detail": "Invalid Content-Length header"})
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.exception_handler(ValueError)
async def value_error_handler(_request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/")
def root():
    return {
        "service": "Personal Python Learning & QA API",
        "version": "3.0.0",
        "status": "ok",
        "health": "/api/health",
        "readiness": "/api/ready",
        "documentation": "/docs",
    }


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "model_ready": True,
        "entry_count": len(service.records),
        "retrieval": service.retrieval_mode,
        "artifact_fresh": bool(service.freshness.get("fresh")),
    }


@app.get("/api/ready")
def ready():
    is_fresh = bool(service.freshness.get("fresh"))
    return {
        "ready": True,
        "artifact_fresh": is_fresh,
        "entry_count": len(service.records),
        "freshness": service.freshness,
    }


@app.get("/api/model-info")
def model_info():
    return service.model_info()


@app.post("/api/chat")
def chat(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question cannot be empty")
    try:
        return service.chat(
            question,
            conversation_id=request.conversation_id,
            level=request.level,
            category=request.category,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/analyze-code")
def analyze_code_endpoint(request: CodeAnalyzeRequest):
    return service.analyze_code_snippet(request.code)


@app.get("/api/knowledge")
def knowledge(
    category: str | None = Query(default=None),
    subcategory: str | None = Query(default=None),
    difficulty: str | None = Query(default=None),
    quality_status: str | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    records = service.records
    if category:
        cl = category.lower()
        records = [r for r in records if r["category"].lower() == cl]
    if subcategory:
        sl = subcategory.lower()
        records = [r for r in records if str(r.get("subcategory", "")).lower() == sl]
    if difficulty:
        dl = difficulty.lower()
        records = [r for r in records if r["difficulty"].lower() == dl]
    if quality_status:
        ql = quality_status.lower()
        records = [r for r in records if str(r.get("quality_status", "")).lower() == ql]
    if search:
        needle = search.lower()
        records = [r for r in records if needle in json.dumps(r).lower()]
    total = len(records)
    return {"count": total, "offset": offset, "limit": limit, "entries": records[offset: offset + limit]}


@app.get("/api/knowledge/categories")
def categories():
    counts: dict[str, int] = {}
    subcats: dict[str, set[str]] = {}
    for r in service.records:
        c = r["category"]
        counts[c] = counts.get(c, 0) + 1
        subcats.setdefault(c, set()).add(str(r.get("subcategory", "")))
    return {
        "categories": [
            {"name": name, "count": count, "subcategories": sorted(s for s in subcats[name] if s)}
            for name, count in sorted(counts.items())
        ]
    }


@app.get("/api/knowledge/{entry_id}")
def knowledge_entry(entry_id: str):
    record = next((item for item in service.records if item["id"] == entry_id), None)
    if record is None:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    return record


@app.get("/api/curriculum")
def curriculum():
    return service.get_curriculum()


@app.get("/api/glossary")
def glossary(search: str | None = Query(default=None)):
    return service.get_glossary(search)


@app.get("/api/practice")
def practice(
    mode: str = Query(default="flashcards", pattern="^(flashcards|quiz|output)$"),
    category: str | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
):
    return service.get_practice(mode=mode, category=category, limit=limit)


@app.get("/api/analytics")
def analytics():
    return service.analytics()


@app.get("/api/evaluation")
def evaluation():
    return service.evaluation()


@app.post("/api/feedback")
def feedback(request: FeedbackRequest):
    return service.save_feedback(request.model_dump())


@app.get("/api/feedback/stats")
def feedback_stats():
    return service.feedback_stats()


@app.get("/api/conversations")
def conversations(search: str | None = Query(default=None)):
    return {"conversations": service.list_conversations(search=search)}


@app.get("/api/conversations/{conversation_id}")
def conversation(conversation_id: str):
    cid = validate_conversation_id(conversation_id)
    result = service.get_conversation(cid)
    if result is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return result


@app.delete("/api/conversations/{conversation_id}")
def delete_conversation(conversation_id: str):
    cid = validate_conversation_id(conversation_id)
    deleted = service.delete_conversation(cid)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"deleted": True}
