# Final Performance Report

Measured on Linux with Python `3.12.16` via `scripts/benchmark.py` (saved to `reports/performance_benchmark.json`).

## Before vs. After

| Measurement | Baseline (507 entries) | Upgraded (245 curated entries) | Change |
|---|---:|---:|---|
| KB load (`load_knowledge_base`) | `9.8 ms` | **`3.569 ms`** | **−63.6% faster** |
| Cold retriever build (TF-IDF + BM25) | `142.7 ms` | **`118.6 ms`** | **−16.9% faster** |
| Warm query median (100 runs) | `4.503 ms` | **`2.777 ms`** | **−38.3% faster** |
| Warm query p95 | `5.176 ms` | **`2.989 ms`** | **−42.3% faster** |
| Warm query p99 | N/A | **`3.349 ms`** | — |
| End-to-end API `POST /api/chat` median (incl. atomic write + fsync) | N/A | **`19.439 ms`** | — |
| Max RSS (benchmark process incl. TestClient, numpy, sklearn) | `179,812 KB` | `210,440 KB` | +17% (BM25 + FastAPI TestClient loaded in same process) |
| Previous frontend `dist/` bundle size | N/A | `354,289 bytes` | Pre-upgrade bundle (rebuild after `npm install`) |

All retrieval and intent operations run purely on CPU with zero network calls and zero external API latency.
