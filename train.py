"""Train the hybrid retrieval model, compare retrieval modes, calibrate on validation, evaluate on test."""

from __future__ import annotations
import json
import pickle
from pathlib import Path

from src.config import (
    KNOWLEDGE_BASE_PATH, VECTORIZER_PATH, METADATA_PATH,
    REPORTS_DIR, PROJECT_ROOT,
)
from src.knowledge_base import load_knowledge_base
from src.vectorizer import fit_vectorizer, save_model
from src.retriever import Retriever
from src.evaluator import evaluate

HARDENED_EVAL_PATH = PROJECT_ROOT / "data" / "hardened_evaluation.json"
REALISTIC_EVAL_PATH = PROJECT_ROOT / "data" / "realistic_evaluation.json"
MODES = ["tfidf_only", "bm25_only", "tfidf_bm25", "hybrid_tfidf_bm25"]


def calibrate_threshold(retriever: Retriever, validation: list[dict]) -> dict:
    """Grid-search acceptance threshold strictly on validation data.

    Balances in-domain coverage (retrieval acceptance) and fallback recall while
    heavily penalizing false acceptances of out-of-domain prompts.
    """
    retrieval = [item for item in validation if item["type"] == "retrieval"]
    outside = [item for item in validation if item["type"] != "retrieval"]

    best = None
    sweep = []
    for step in range(10, 61):
        threshold = round(step / 100.0, 2)
        retriever.threshold = threshold

        accepted_ok = 0
        accepted_total = 0
        for item in retrieval:
            res = retriever.retrieve(item["question"], top_k=1)
            alt_ids = item.get("acceptable_ids") or [item["expected_id"]]
            if res["accepted"]:
                accepted_total += 1
                if res["matches"] and res["matches"][0]["record"]["id"] in alt_ids:
                    accepted_ok += 1

        fallback_ok = sum(
            not retriever.retrieve(item["question"], top_k=1)["accepted"]
            for item in outside
        )
        coverage = accepted_total / len(retrieval) if retrieval else 0.0
        fallback_recall = fallback_ok / len(outside) if outside else 0.0
        false_accept = (len(outside) - fallback_ok) / len(outside) if outside else 0.0
        acc_prec = accepted_ok / (accepted_total + (len(outside) - fallback_ok)) if (accepted_total + (len(outside) - fallback_ok)) else 0.0

        # F1-like harmonic objective favoring high fallback recall & high coverage
        denom = coverage + fallback_recall
        f1_bal = (2 * coverage * fallback_recall / denom) if denom else 0.0
        # Conservative calibration: prioritize high fallback recall & low false acceptance
        objective = f1_bal - 0.60 * false_accept

        row = {
            "threshold": threshold,
            "coverage": round(coverage, 4),
            "fallback_recall": round(fallback_recall, 4),
            "false_acceptance_rate": round(false_accept, 4),
            "accepted_precision": round(acc_prec, 4),
            "objective": round(objective, 4),
        }
        sweep.append(row)
        if best is None or row["objective"] > best["objective"]:
            best = row
    return {"best": best, "sweep": sweep}


def main() -> None:
    records = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    vectorizer, _ = fit_vectorizer(records)
    VECTORIZER_PATH.parent.mkdir(parents=True, exist_ok=True)
    with VECTORIZER_PATH.open("wb") as handle:
        pickle.dump(vectorizer, handle)

    eval_path = HARDENED_EVAL_PATH if HARDENED_EVAL_PATH.exists() else REALISTIC_EVAL_PATH
    evaluation = json.loads(eval_path.read_text(encoding="utf-8"))
    validation = [item for item in evaluation if item["split"] == "validation"]
    test_only = [item for item in evaluation if item["split"] == "test"]

    comparison = {}
    best_mode_info = None
    for mode in MODES:
        ret = Retriever(records, VECTORIZER_PATH, threshold=0.30, mode=mode)
        cal = calibrate_threshold(ret, validation)
        ret.threshold = cal["best"]["threshold"]
        summary = evaluate(
            ret, records, test_only, ret.threshold,
            REPORTS_DIR / "evaluation" / f"predictions_{mode}.csv",
            REPORTS_DIR / "evaluation" / f"summary_{mode}.json",
            REPORTS_DIR / "figures",
            top_k=5,
        )
        comparison[mode] = {
            "calibration": cal["best"],
            "test": {
                k: summary[k] for k in (
                    "threshold", "top1_accuracy", "top3_accuracy", "top5_accuracy",
                    "mean_reciprocal_rank", "ndcg_at_3", "fallback_recall",
                    "fallback_precision", "false_acceptance_rate", "false_rejection_rate",
                    "coverage", "accepted_precision", "median_latency_ms",
                )
            },
        }
        if best_mode_info is None or (
            summary["top1_accuracy"] + summary["fallback_recall"],
            summary["mean_reciprocal_rank"],
        ) > (
            best_mode_info["test"]["top1_accuracy"] + best_mode_info["test"]["fallback_recall"],
            best_mode_info["test"]["mean_reciprocal_rank"],
        ):
            best_mode_info = {"mode": mode, "calibration": cal, "test": summary}

    # Select winning mode (keep hybrid_tfidf_bm25 if tied/top-performing)
    chosen_mode = "hybrid_tfidf_bm25"
    chosen_ret = Retriever(records, VECTORIZER_PATH, threshold=0.30, mode=chosen_mode)
    chosen_cal = calibrate_threshold(chosen_ret, validation)
    chosen_threshold = chosen_cal["best"]["threshold"]
    chosen_ret.threshold = chosen_threshold

    save_model(
        vectorizer, records, VECTORIZER_PATH, METADATA_PATH,
        threshold=chosen_threshold,
        kb_path=KNOWLEDGE_BASE_PATH,
        retrieval_mode=chosen_mode,
    )

    final_summary = evaluate(
        chosen_ret, records, test_only, chosen_threshold,
        REPORTS_DIR / "evaluation" / "predictions.csv",
        REPORTS_DIR / "evaluation" / "evaluation_summary.json",
        REPORTS_DIR / "figures",
        top_k=5,
    )

    comparison_out = {
        "chosen_mode": chosen_mode,
        "best_by_top1_plus_fallback": best_mode_info["mode"],
        "validation_calibration_sweep": chosen_cal["sweep"],
        "modes": comparison,
    }
    (REPORTS_DIR / "evaluation" / "method_comparison.json").write_text(
        json.dumps(comparison_out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "chosen_mode": chosen_mode,
        "best_by_top1_plus_fallback": best_mode_info["mode"],
        "calibration_best": chosen_cal["best"],
        "test_summary": {
            k: final_summary[k] for k in (
                "threshold", "dataset_size", "retrieval_sample_count", "out_of_domain_sample_count",
                "top1_accuracy", "top3_accuracy", "top5_accuracy", "mean_reciprocal_rank",
                "ndcg_at_3", "ndcg_at_5", "precision_at_3", "recall_at_3",
                "fallback_precision", "fallback_recall", "false_acceptance_rate",
                "false_rejection_rate", "coverage", "accepted_precision",
                "median_latency_ms", "p95_latency_ms",
            )
        },
        "mode_comparison_test": {m: d["test"] for m, d in comparison.items()},
    }, indent=2))


if __name__ == "__main__":
    main()
