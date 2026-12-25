"""Comprehensive IR and fallback evaluation module."""

from __future__ import annotations
import csv
import json
import math
import time
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


def _dcg(relevances: list[int]) -> float:
    return sum((rel / math.log2(i + 2)) for i, rel in enumerate(relevances))


def _ndcg_at_k(top_ids: list[str], expected_id: str, k: int) -> float:
    rels = [1 if tid == expected_id else 0 for tid in top_ids[:k]]
    ideal = sorted(rels, reverse=True)
    if sum(ideal) == 0:
        return 0.0
    idcg = _dcg([1])  # single ground-truth relevant item at rank 1
    return _dcg(rels) / idcg if idcg > 0 else 0.0


def evaluate(
    retriever,
    records,
    evaluation_data: list[dict],
    threshold: float,
    predictions_path: str | Path,
    summary_path: str | Path,
    figures_dir: str | Path,
    top_k: int = 5,
) -> dict:
    """Evaluate retrieval ranking, fallback precision/recall, nDCG, and per-slice metrics."""
    id_to_rec = {r["id"]: r for r in records}
    predictions: list[dict] = []
    latencies_ms: list[float] = []

    retrieval_items = [item for item in evaluation_data if item["type"] == "retrieval"]
    fallback_items = [item for item in evaluation_data if item["type"] != "retrieval"]

    for item in evaluation_data:
        t0 = time.perf_counter()
        result = retriever.retrieve(item["question"], top_k=top_k)
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)
        top_ids = [match["record"]["id"] for match in result["matches"]]
        top_score = result["matches"][0]["score"] if result["matches"] else 0.0
        exp_id = item.get("expected_id")
        alt_ids = item.get("acceptable_ids") or ([exp_id] if exp_id else [])
        exp_rec = id_to_rec.get(exp_id) if exp_id else None

        hit1 = bool(top_ids and top_ids[0] in alt_ids)
        hit3 = any(tid in alt_ids for tid in top_ids[:3])
        hit5 = any(tid in alt_ids for tid in top_ids[:5])
        rank = None
        for idx, tid in enumerate(top_ids):
            if tid in alt_ids:
                rank = idx + 1
                break

        predictions.append({
            "question": item["question"],
            "expected_id": exp_id,
            "acceptable_ids": "|".join(alt_ids),
            "predicted_id": top_ids[0] if top_ids else None,
            "top_ids": "|".join(top_ids),
            "top_score": round(top_score, 4),
            "accepted": result["accepted"],
            "rejection_reason": result.get("rejection_reason") or "",
            "type": item["type"],
            "query_style": item.get("query_style", item["type"]),
            "split": item["split"],
            "category": exp_rec["category"] if exp_rec else "out_of_domain",
            "difficulty": exp_rec["difficulty"] if exp_rec else "out_of_domain",
            "hit1": hit1 if item["type"] == "retrieval" else None,
            "hit3": hit3 if item["type"] == "retrieval" else None,
            "hit5": hit5 if item["type"] == "retrieval" else None,
            "rank": rank,
        })

    r_preds = [p for p in predictions if p["type"] == "retrieval"]
    f_preds = [p for p in predictions if p["type"] != "retrieval"]

    rc = len(r_preds)
    fc = len(f_preds)

    top1_correct = sum(bool(p["hit1"]) for p in r_preds)
    top3_correct = sum(bool(p["hit3"]) for p in r_preds)
    top5_correct = sum(bool(p["hit5"]) for p in r_preds)
    mrr = sum((1.0 / p["rank"]) if p["rank"] else 0.0 for p in r_preds) / rc if rc else 0.0
    p_at_1 = top1_correct / rc if rc else 0.0
    p_at_3 = sum(int(bool(p["hit3"])) / 3.0 for p in r_preds) / rc if rc else 0.0
    r_at_3 = top3_correct / rc if rc else 0.0
    ndcg_3 = sum(
        _ndcg_at_k(p["top_ids"].split("|"), next((t for t in p["top_ids"].split("|")[:3] if t in p["acceptable_ids"].split("|")), p["expected_id"] or ""), 3)
        for p in r_preds
    ) / rc if rc else 0.0
    ndcg_5 = sum(
        _ndcg_at_k(p["top_ids"].split("|"), next((t for t in p["top_ids"].split("|")[:5] if t in p["acceptable_ids"].split("|")), p["expected_id"] or ""), 5)
        for p in r_preds
    ) / rc if rc else 0.0

    # Fallback metrics (negative = fallback/OOD)
    fallback_true = sum(not p["accepted"] for p in f_preds)
    false_acceptance = sum(p["accepted"] for p in f_preds)
    rejected_in_domain = sum(not p["accepted"] for p in r_preds)
    accepted_in_domain = sum(p["accepted"] for p in r_preds)
    accepted_total = accepted_in_domain + false_acceptance
    accepted_correct_top1 = sum(p["accepted"] and bool(p["hit1"]) for p in r_preds)

    fallback_precision = fallback_true / (fallback_true + rejected_in_domain) if (fallback_true + rejected_in_domain) else 0.0
    fallback_recall = fallback_true / fc if fc else 0.0
    far = false_acceptance / fc if fc else 0.0
    frr = rejected_in_domain / rc if rc else 0.0
    coverage = accepted_in_domain / rc if rc else 0.0
    accepted_precision = accepted_correct_top1 / accepted_total if accepted_total else 0.0

    # Slice breakdowns
    def slice_stats(preds: list[dict], key: str) -> dict:
        buckets: dict[str, list[dict]] = defaultdict(list)
        for p in preds:
            buckets[p[key]].append(p)
        out = {}
        for k, items in sorted(buckets.items()):
            n = len(items)
            out[k] = {
                "count": n,
                "top1_accuracy": round(sum(bool(x["hit1"]) for x in items) / n, 4),
                "top3_accuracy": round(sum(bool(x["hit3"]) for x in items) / n, 4),
                "accepted_rate": round(sum(x["accepted"] for x in items) / n, 4),
            }
        return out

    sorted_lat = sorted(latencies_ms)
    median_lat = sorted_lat[len(sorted_lat) // 2] if sorted_lat else 0.0
    p95_lat = sorted_lat[min(len(sorted_lat) - 1, int(len(sorted_lat) * 0.95))] if sorted_lat else 0.0

    summary = {
        "threshold": round(float(threshold), 4),
        "dataset_size": len(predictions),
        "retrieval_sample_count": rc,
        "out_of_domain_sample_count": fc,
        "top1_accuracy": round(top1_correct / rc, 4) if rc else 0.0,
        "top3_accuracy": round(top3_correct / rc, 4) if rc else 0.0,
        "top5_accuracy": round(top5_correct / rc, 4) if rc else 0.0,
        "mean_reciprocal_rank": round(mrr, 4),
        "precision_at_1": round(p_at_1, 4),
        "precision_at_3": round(p_at_3, 4),
        "recall_at_3": round(r_at_3, 4),
        "ndcg_at_3": round(ndcg_3, 4),
        "ndcg_at_5": round(ndcg_5, 4),
        "fallback_precision": round(fallback_precision, 4),
        "fallback_recall": round(fallback_recall, 4),
        "false_acceptance_rate": round(far, 4),
        "false_rejection_rate": round(frr, 4),
        "coverage": round(coverage, 4),
        "accepted_precision": round(accepted_precision, 4),
        "correct_top1": top1_correct,
        "correct_top3": top3_correct,
        "correct_top5": top5_correct,
        "false_acceptances": false_acceptance,
        "false_rejections": rejected_in_domain,
        "median_latency_ms": round(median_lat, 3),
        "p95_latency_ms": round(p95_lat, 3),
        "by_query_style": slice_stats(r_preds, "query_style"),
        "by_difficulty": slice_stats(r_preds, "difficulty"),
        "by_category": slice_stats(r_preds, "category"),
    }

    predictions_path = Path(predictions_path)
    predictions_path.parent.mkdir(parents=True, exist_ok=True)
    with predictions_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(predictions[0].keys()))
        writer.writeheader()
        writer.writerows(predictions)

    summary_path = Path(summary_path)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    figures_dir = Path(figures_dir)
    figures_dir.mkdir(parents=True, exist_ok=True)
    labels = ["Top-1", "Top-3", "MRR", "nDCG@3", "Fallback\nRecall", "Accepted\nPrecision"]
    values = [
        summary["top1_accuracy"], summary["top3_accuracy"], summary["mean_reciprocal_rank"],
        summary["ndcg_at_3"], summary["fallback_recall"], summary["accepted_precision"],
    ]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(labels, values, color=["#2563EB", "#0891B2", "#4F46E5", "#7C3AED", "#10B981", "#F59E0B"])
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Score")
    ax.set_title("Personal Python Chatbot — Realistic Held-Out Evaluation")
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.02, f"{val:.2f}", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(figures_dir / "retrieval_performance.png", dpi=140)
    plt.close(fig)
    return summary
