# Full Audit Report

## Baseline Preserved

The original Streamlit application is archived at `archive/app_streamlit.py`. Historical baseline: 120 knowledge entries, 130 evaluation questions, threshold 0.33, top-1 100%, top-3 100%, MRR 1.000, fallback recall 100%, false acceptance 0%.

## Findings

- The original knowledge base covered 120 topics but lacked deep advanced coverage in concurrency, descriptors, metaclasses, packaging, debugging, and practical interview scenarios.
- TF-IDF and character n-grams were useful, but retrieval was entirely lexical.
- The original entry schema did not consistently include subcategory, detailed explanation, expected output, source metadata, or alternative phrasings.
- The historical evaluation was only 130 questions and contained a synthetic distribution, so it did not prove general Python expertise.
- The Streamlit UI was not suitable for a reusable typed API or required multi-page product navigation.
- The retrieval index is now loaded once by the FastAPI service instead of being rebuilt per request.

## Baseline Limitations

No embeddings or paid APIs were added. The upgraded system remains retrieval-based and explicitly rejects insufficient matches.
