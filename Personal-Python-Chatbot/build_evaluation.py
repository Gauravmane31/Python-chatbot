import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
records = json.loads((ROOT / "data" / "knowledge_base.json").read_text(encoding="utf-8"))
questions = []

patterns = [
    lambda r: r["question"],
    lambda r: f"Can you explain {r['question'].lower().rstrip('?')}?",
    lambda r: f"I want to know {r['question'].lower().rstrip('?')}",
]
for index, record in enumerate(records):
    question = patterns[index % len(patterns)](record)
    questions.append({
        "question": question,
        "expected_id": record["id"],
        "type": "retrieval",
        "split": "validation" if index < 36 else "test",
    })

outside = [
    ("What is the capital of France?", "test"),
    ("Who won the cricket world cup?", "test"),
    ("How do I repair a car engine?", "test"),
    ("What is photosynthesis?", "test"),
    ("How much does a house cost?", "test"),
    ("Explain quantum mechanics", "validation"),
    ("What caused the second world war?", "validation"),
    ("Who painted the Mona Lisa?", "validation"),
    ("How do I cook biryani?", "validation"),
    ("What is the stock market?", "validation"),
]
for question, split in outside:
    questions.append({"question": question, "expected_id": None, "type": "out_of_domain", "split": split})

(ROOT / "data" / "evaluation_questions.json").write_text(
    json.dumps(questions, indent=2, ensure_ascii=False), encoding="utf-8"
)
print(f"Wrote {len(questions)} evaluation questions")
