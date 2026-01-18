from pipeline.consistency import evaluate_consistency


def test_consistent_outputs_pass():
    outputs = [
        {"status": "SUCCESS", "result": {"answer": "Eligible"}},
        {"status": "SUCCESS", "result": {"answer": "Eligible"}},
    ]

    result = evaluate_consistency(outputs)
    assert result["consistent"] is True
    assert result["consistency_score"] == 1.0


def test_conflicting_outputs_fail():
    outputs = [
        {"status": "SUCCESS", "result": {"answer": "Eligible"}},
        {"status": "SUCCESS", "result": {"answer": "Not Eligible"}},
    ]

    result = evaluate_consistency(outputs)
    assert result["consistent"] is False
    assert "answer" in result["divergent_fields"]
