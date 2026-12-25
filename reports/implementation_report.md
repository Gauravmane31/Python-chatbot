# Personal Python Chatbot - Implementation Report

## Implementation

Created a complete project in `Personal-Python-Chatbot/` with:

- Core modules: preprocessing, knowledge base loading, vectorization, retrieval, chatbot, evaluation, utilities, and configuration
- Data: 120-entry knowledge base, 130-entry evaluation dataset, feedback JSON
- Application: Streamlit chat interface
- Training: data generation, vectorizer training, threshold calibration, and evaluation
- Tests: 16 pytest cases across preprocessing, loading, vectorization, retrieval, chatbot, feedback, and evaluation
- Reports: CSV predictions, JSON summary, and retrieval performance chart

## Knowledge Base

The knowledge base contains 120 unique entries.

| Category | Entries |
|---|---:|
| Fundamentals | 16 |
| Strings | 5 |
| Lists | 6 |
| Tuples | 1 |
| Sets | 2 |
| Dictionaries | 4 |
| Data Structures | 2 |
| Functions | 15 |
| Object-Oriented Programming | 15 |
| Exceptions | 7 |
| File Handling | 8 |
| Advanced | 14 |
| Libraries | 12 |
| Coding Concepts | 13 |

## NLP Pipeline

Text is normalized to lowercase while retaining technical tokens such as `*args`, `**kwargs`, `__init__`, and `O(n)`. The final model uses a hybrid FeatureUnion of:

- Word TF-IDF with 1–2 word grams
- Character TF-IDF with 3–5 character grams
- Sublinear term frequency and cosine similarity

Each entry is represented from its question, keywords, and related questions. Answers are not included in vectorized retrieval representations.

## Evaluation

Threshold calibration used 41 validation questions. The held-out test set contained 89 questions: 84 retrieval questions and 5 out-of-domain questions.

- Calibrated threshold: 0.33
- Top-1 accuracy: 100% (84/84)
- Top-3 accuracy: 100% (84/84)
- MRR: 1.000
- Precision@3: 33.33%
- Fallback precision: 100%
- Fallback recall: 100%
- False acceptance rate: 0% (0/5)

## Testing

The final verification passed 16 tests. Python compilation checks also passed.

## Application Verification

- Streamlit health endpoint returned `ok`
- The server started successfully on port 8501
- Known question: “What is a Python list?” returned `py015` with similarity 0.8024
- Paraphrase: “How do if statements work?” returned `py007` with similarity 0.4020
- Unrelated question: “What is the capital of France?” was rejected
- The server was stopped after verification

## Commands

```bash
cd Personal-Python-Chatbot
source .venv/bin/activate
python build_data.py
python build_evaluation.py
python train.py
pytest -q
python -m compileall -q src app.py train.py build_data.py build_evaluation.py
streamlit run app.py
```

## Limitations

The chatbot is restricted to the curated knowledge base. It does not perform reasoning, execute code, browse information, or answer queries outside its coverage reliably. Hybrid TF-IDF similarity is strongest for explicit lexical overlap and may struggle with distant semantic paraphrases.
