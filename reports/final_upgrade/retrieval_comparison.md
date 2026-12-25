# Retrieval Comparison

## Original System

- TF-IDF word 1–2 grams plus character 3–5 grams
- Cosine similarity
- Threshold 0.33
- Historical top-1/top-3 100% on the original 130-question dataset

## Improved System

- Same hybrid TF-IDF baseline
- Alternative phrasings, subcategories, and topics are included in the retrieval representation
- Structured keyword and exact-phrase bonuses are applied modestly
- Threshold 0.34 selected only from the upgraded validation split
- The knowledge index is loaded once during FastAPI startup

The improved implementation is not a semantic embedding system and does not fabricate semantic certainty.
