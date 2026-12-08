"""Optional SMT-LIB verification and bounded dataset experiments."""
import json
from pathlib import Path
from typing import Any
from .safe_eval import evaluate_rows

def load_evidence(path: str | None) -> list[dict[str, Any]]:
    if not path: return []
    file = Path(path)
    if file.suffix.lower() == ".json":
        data = json.loads(file.read_text(encoding="utf-8"))
        if isinstance(data, dict): data = data.get("evidence", [data])
        if not isinstance(data, list): raise ValueError("Evidence JSON must be a list or contain an 'evidence' list.")
        return [x if isinstance(x, dict) else {"statement": str(x)} for x in data]
    if file.suffix.lower() == ".csv":
        import csv
        with file.open(newline="", encoding="utf-8") as handle: return list(csv.DictReader(handle))
    raise ValueError("Evidence file must be .json or .csv")

def run_experiment(path: str | None) -> dict[str, Any] | None:
    if not path: return None
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("expression"), str) or not isinstance(data.get("rows"), list):
        raise ValueError("Experiment JSON requires 'expression' and a 'rows' array.")
    return evaluate_rows(data["expression"], data["rows"])

def run_smt2(path: str | None) -> dict[str, Any] | None:
    if not path: return None
    try: import z3
    except ImportError as exc:
        raise RuntimeError("SMT verification requires: pip install 'topos-agent[verification]'") from exc
    solver = z3.Solver()
    solver.from_string(Path(path).read_text(encoding="utf-8"))
    result = solver.check()
    meaning = ("UNSAT: supplied axioms plus negated conjecture are inconsistent; this is a proof only "
               "if the encoding faithfully represents the claim." if result == z3.unsat else
               "SAT: a model exists for the supplied constraints; inspect it as a potential counterexample."
               if result == z3.sat else "UNKNOWN: solver could not decide the supplied constraints.")
    output = {"solver": "Z3", "result": str(result), "meaning": meaning}
    if result == z3.sat: output["model"] = str(solver.model())
    return output
