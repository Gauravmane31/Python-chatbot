"""Comprehensive knowledge-base quality, schema, and duplicate audit script."""

from __future__ import annotations
import json
import re
from collections import Counter
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]
KB_PATH = ROOT / "data" / "knowledge_base.json"
TAX_PATH = ROOT / "data" / "taxonomy.json"
REPORT_PATH = ROOT / "reports" / "kb_audit.json"

REQUIRED_FIELDS = {
    "id", "category", "subcategory", "topic", "question",
    "answer", "short_answer", "detailed_answer", "keywords",
    "related_questions", "difficulty", "source", "content_origin", "quality_status",
}
PLACEHOLDER_RE = re.compile(r"\b(practical core|data container|function behavior|object-oriented|advanced python|exception handling|file handling|module or environment|concurrency|python library|development practice|practical programming|interview preparation)\s+topic\s+\d+\b", re.I)


def run_audit(kb_path: Path = KB_PATH, tax_path: Path = TAX_PATH) -> dict:
    records = json.loads(kb_path.read_text(encoding="utf-8"))
    tax = json.loads(tax_path.read_text(encoding="utf-8")) if tax_path.exists() else {"categories": []}
    canonical_cats = {c["name"] for c in tax["categories"]}
    ids = [r.get("id") for r in records]
    id_set = set(ids)

    missing_fields = []
    bad_categories = []
    bad_difficulties = []
    dangling_refs = []
    placeholders = []
    missing_code = []
    missing_output = []
    missing_source_url = []

    for r in records:
        rid = r.get("id", "?")
        miss = sorted(REQUIRED_FIELDS - set(r.keys()))
        if miss:
            missing_fields.append({"id": rid, "missing": miss})
        if canonical_cats and r.get("category") not in canonical_cats:
            bad_categories.append({"id": rid, "category": r.get("category")})
        if r.get("difficulty") not in {"Beginner", "Intermediate", "Advanced"}:
            bad_difficulties.append({"id": rid, "difficulty": r.get("difficulty")})
        for ref_field in ("prerequisites", "related_ids"):
            bad = [x for x in r.get(ref_field, []) if x not in id_set]
            if bad:
                dangling_refs.append({"id": rid, "field": ref_field, "dangling": bad})
        if PLACEHOLDER_RE.search(r.get("question", "") + " " + r.get("topic", "")):
            placeholders.append(rid)
        if not str(r.get("code_example", "")).strip():
            missing_code.append(rid)
        if not str(r.get("expected_output", "")).strip():
            missing_output.append(rid)
        if not (isinstance(r.get("source"), dict) and r["source"].get("url")):
            missing_source_url.append(rid)

    # Exact duplicate questions
    q_counts = Counter(r["question"].strip().lower() for r in records)
    exact_dups = [{"question": q, "count": c} for q, c in q_counts.items() if c > 1]

    # Near-duplicate question detection (TF-IDF cosine > 0.85)
    questions = [r["question"] for r in records]
    vec = TfidfVectorizer(ngram_range=(1, 2), lowercase=True).fit_transform(questions)
    sim = cosine_similarity(vec)
    near_dups = []
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            if sim[i, j] >= 0.85:
                near_dups.append({
                    "id_a": records[i]["id"], "q_a": records[i]["question"],
                    "id_b": records[j]["id"], "q_b": records[j]["question"],
                    "similarity": round(float(sim[i, j]), 4),
                })

    report = {
        "total_entries": len(records),
        "unique_ids": len(id_set),
        "duplicate_ids": len(ids) - len(id_set),
        "by_origin": dict(Counter(r.get("content_origin", "unknown") for r in records)),
        "by_quality_status": dict(Counter(r.get("quality_status", "unknown") for r in records)),
        "by_code_validation": dict(Counter(r.get("code_validation", "unknown") for r in records)),
        "by_difficulty": dict(Counter(r.get("difficulty", "unknown") for r in records)),
        "by_category": dict(sorted(Counter(r.get("category", "unknown") for r in records).items())),
        "placeholder_count": len(placeholders),
        "placeholder_ids": placeholders[:20],
        "exact_duplicate_questions": exact_dups,
        "near_duplicate_pairs": sorted(near_dups, key=lambda x: x["similarity"], reverse=True),
        "missing_fields_count": len(missing_fields),
        "missing_fields": missing_fields[:20],
        "bad_categories_count": len(bad_categories),
        "bad_difficulties_count": len(bad_difficulties),
        "dangling_refs_count": len(dangling_refs),
        "missing_code_count": len(missing_code),
        "missing_output_count": len(missing_output),
        "missing_source_url_count": len(missing_source_url),
        "has_comparison_table": sum(bool(r.get("comparison_table")) for r in records),
        "has_time_complexity": sum(bool(r.get("time_complexity")) for r in records),
        "has_common_mistakes": sum(bool(r.get("common_mistakes")) for r in records),
        "has_prerequisites": sum(bool(r.get("prerequisites")) for r in records),
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    report = run_audit()
    print(json.dumps({
        "total_entries": report["total_entries"],
        "by_origin": report["by_origin"],
        "by_quality_status": report["by_quality_status"],
        "by_code_validation": report["by_code_validation"],
        "placeholders": report["placeholder_count"],
        "exact_dups": len(report["exact_duplicate_questions"]),
        "near_dups": len(report["near_duplicate_pairs"]),
        "missing_fields": report["missing_fields_count"],
        "bad_categories": report["bad_categories_count"],
        "dangling_refs": report["dangling_refs_count"],
        "missing_code": report["missing_code_count"],
        "missing_output": report["missing_output_count"],
    }, indent=2))
    if report["near_duplicate_pairs"]:
        print("\nTop near-duplicate pairs (>= 0.85):")
        for pair in report["near_duplicate_pairs"][:15]:
            print(f"  {pair['similarity']:.2f}: {pair['id_a']} ({pair['q_a']}) <-> {pair['id_b']} ({pair['q_b']})")


if __name__ == "__main__":
    main()
