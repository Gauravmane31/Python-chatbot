import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
records = json.loads((ROOT / "data" / "knowledge_base.json").read_text(encoding="utf-8"))
patterns = {
    "development": [
        "I need to understand {topic}.",
        "Give me a practical explanation of {topic}.",
        "How should Python developers use {topic}?",
    ],
    "validation": [
        "Please explain {topic} for an engineering student.",
        "What is {topic} and why does it matter?",
        "Show the purpose and behavior of {topic}.",
    ],
    "test": [
        "How does {topic} work in Python?",
        "Could you describe {topic} with an example?",
        "Why is {topic} important in Python?",
    ],
}
items = []
split_limits = {"development": 100, "validation": 100, "test": 100}
offset = 0
for split, limit in split_limits.items():
    for i in range(limit):
        record = records[(offset + i) % len(records)]
        topic = record.get("topic") or record["question"].rstrip("?")
        template = patterns[split][i % len(patterns[split])]
        items.append({"question": template.format(topic=topic), "expected_id": record["id"], "type": "retrieval", "split": split})
    offset += limit

ood = [
    "Who won the latest cricket championship?",
    "What is the capital of Germany?",
    "Explain the causes of inflation.",
    "How do I replace a bicycle tire?",
    "What is the most popular painting in the Louvre?",
    "How do I cook vegetable pasta?",
    "Who developed the theory of relativity?",
    "What is the weather in Mumbai?",
]
for i in range(100):
    split = "development" if i < 30 else "validation" if i < 65 else "test"
    items.append({"question": ood[i % len(ood)], "expected_id": None, "type": "out_of_domain", "split": split})

path = ROOT / "data" / "upgrade_evaluation.json"
path.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {len(items)} upgraded evaluation questions")
