# Performance Report

Measured on the project Linux environment with Python 3.12.

| Measurement | Result |
|---|---:|
| Knowledge load | 9.8 ms |
| Retriever cold construction | 142.7 ms |
| Warm query median | 4.503 ms |
| Warm query p95 | 5.176 ms |
| Measured process max RSS | 179,812 KB |

The retriever and vectorizer are loaded once in the FastAPI service. Cold construction includes knowledge loading and TF-IDF matrix construction.
