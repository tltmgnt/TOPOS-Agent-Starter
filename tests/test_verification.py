import json
from topos.verification import load_evidence, run_experiment

def test_loads_json_evidence(tmp_path):
    file = tmp_path / "evidence.json"
    file.write_text(json.dumps({"evidence": [{"statement": "Observed value", "source": "lab"}]}))
    assert load_evidence(str(file))[0]["source"] == "lab"

def test_bounded_experiment(tmp_path):
    file = tmp_path / "experiment.json"
    file.write_text(json.dumps({"expression": "n % 2 == 0", "rows": [{"n": 2}, {"n": 3}]}))
    result = run_experiment(str(file))
    assert result["matches"] == 1
    assert "Finite-sample" in result["interpretation"]
