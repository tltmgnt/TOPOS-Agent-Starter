import pytest
from topos.safe_eval import evaluate_rows

def test_predicate_over_rows():
    result = evaluate_rows("x >= 2 and active == True", [
        {"x": 1, "active": True}, {"x": 2, "active": True}, {"x": 3, "active": False}])
    assert result["matches"] == 1
    assert result["rows_tested"] == 3
    assert result["match_rate"] == pytest.approx(1 / 3)

def test_rejects_calls_and_attributes():
    with pytest.raises(ValueError):
        evaluate_rows("__import__('os').system('echo unsafe')", [{"x": 1}])

def test_empty_dataset():
    assert evaluate_rows("x > 0", [])["match_rate"] is None
