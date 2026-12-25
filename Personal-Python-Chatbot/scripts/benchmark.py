"""Measure startup, KB load, retrieval latency, API latency, memory RSS, and bundle size."""

from __future__ import annotations
import json
import resource
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.knowledge_base import load_knowledge_base
from src.retriever import Retriever
from src.config import KNOWLEDGE_BASE_PATH, METADATA_PATH, VECTORIZER_PATH, REPORTS_DIR


def main() -> None:
    t0 = time.perf_counter()
    records = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    kb_load_ms = (time.perf_counter() - t0) * 1000.0

    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    t1 = time.perf_counter()
    retriever = Retriever(records, VECTORIZER_PATH, meta["threshold"])
    cold_build_ms = (time.perf_counter() - t1) * 1000.0

    queries = [
        "What is a Python list?",
        "list vs tuple vs set vs dict",
        "How do Python decorators work?",
        "AttributeError: NoneType object",
        "threading vs multiprocessing vs asyncio",
        "Big-O time complexity of dict lookup",
        "What is the capital of France?",
        "decorater",
        "python me list aur tuple me kya farak hai",
        "two pointers sliding window",
    ]
    # Warm-up
    for q in queries:
        retriever.retrieve(q, top_k=3)

    times = []
    for _ in range(10):
        for q in queries:
            s = time.perf_counter()
            retriever.retrieve(q, top_k=3)
            times.append((time.perf_counter() - s) * 1000.0)
    times.sort()
    median_ms = times[len(times) // 2]
    p95_ms = times[int(len(times) * 0.95)]
    p99_ms = times[int(len(times) * 0.99)]

    # API latency via FastAPI TestClient
    from fastapi.testclient import TestClient
    from backend.app.main import app
    client = TestClient(app)
    api_times = []
    for q in queries[:5]:
        s = time.perf_counter()
        res = client.post("/api/chat", json={"question": q})
        api_times.append((time.perf_counter() - s) * 1000.0)
        cid = res.json().get("conversation_id")
        if cid:
            client.delete(f"/api/conversations/{cid}")
    api_times.sort()

    max_rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    # Frontend dist size if present
    dist_dir = ROOT / "frontend" / "dist"
    dist_bytes = sum(p.stat().st_size for p in dist_dir.rglob("*") if p.is_file()) if dist_dir.exists() else None

    report = {
        "kb_entry_count": len(records),
        "kb_load_ms": round(kb_load_ms, 3),
        "retriever_cold_build_ms": round(cold_build_ms, 3),
        "warm_query_median_ms": round(median_ms, 3),
        "warm_query_p95_ms": round(p95_ms, 3),
        "warm_query_p99_ms": round(p99_ms, 3),
        "api_chat_median_ms": round(api_times[len(api_times) // 2], 3),
        "max_rss_kb": max_rss_kb,
        "frontend_dist_bytes": dist_bytes,
    }
    out = REPORTS_DIR / "performance_benchmark.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
