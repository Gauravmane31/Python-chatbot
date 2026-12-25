from src.evaluator import evaluate


class DummyRetriever:
    def retrieve(self, question, top_k=3):
        record = {"id": "a"}
        return {"accepted": True, "matches": [{"record": record, "score": 0.8}]}


def test_evaluation_metrics(tmp_path):
    data = [{"question": "q", "expected_id": "a", "type": "retrieval", "split": "test"}]
    summary = evaluate(
        DummyRetriever(), [], data, 0.2,
        tmp_path / "predictions.csv",
        tmp_path / "summary.json",
        tmp_path / "figures",
    )
    assert summary["top1_accuracy"] == 1
    assert summary["top3_accuracy"] == 1
