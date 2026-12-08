"""Sequential six-specialist workflow with SDK tracing."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from agents import Runner, trace
from . import __version__
from .agents import AUDITOR, FALSIFIER, FORMALIZER, HYPOTHESIS_BUILDER, REFEREE, make_evidence_analyst
from .models import Audit, EvidenceAssessment, Falsification, HypothesisSet, Proposition, Verdict
from .provenance import build_provenance_ledger
from .verification import load_evidence, run_experiment, run_smt2

async def investigate(claim: str, domain: str = "general", evidence_path: str | None = None,
                      experiment_path: str | None = None, smt2_path: str | None = None,
                      web_search: bool = True) -> dict[str, Any]:
    supplied = load_evidence(evidence_path)
    experiment, smt = run_experiment(experiment_path), run_smt2(smt2_path)
    record: dict[str, Any] = {"claim": claim, "domain": domain, "user_evidence": supplied,
        "bounded_experiment": experiment, "smt_verification": smt, "web_search_enabled": web_search}
    evidence_analyst = make_evidence_analyst(web_search)
    with trace("TOPOS investigation", metadata={"domain": domain, "version": __version__}):
        p = await Runner.run(FORMALIZER, f"Domain: {domain}\nClaim: {claim}")
        proposition: Proposition = p.final_output
        record["formalization"] = proposition.model_dump()
        h = await Runner.run(HYPOTHESIS_BUILDER, json.dumps({"claim": claim, "proposition": record["formalization"]}))
        hypotheses: HypothesisSet = h.final_output
        record["hypotheses"] = hypotheses.model_dump()
        evidence_prompt = {"claim": claim, "proposition": record["formalization"],
            "hypotheses": record["hypotheses"], "user_supplied_evidence": supplied,
            "experiment_result": experiment, "smt_result": smt,
            "instruction": "Search for relevant evidence when web retrieval is enabled. Cite URLs. Treat local tests as bounded evidence only."}
        e = await Runner.run(evidence_analyst, json.dumps(evidence_prompt, ensure_ascii=False))
        assessment: EvidenceAssessment = e.final_output
        record["evidence_assessment"] = assessment.model_dump()
        record["evidence_provenance"] = build_provenance_ledger(\n            supplied, record["evidence_assessment"].get("evidence", []))
        f = await Runner.run(FALSIFIER, json.dumps({"claim": claim, "formalization": record["formalization"],
            "hypotheses": record["hypotheses"], "evidence": record["evidence_assessment"],
            "verification": {"experiment": experiment, "smt": smt}}, ensure_ascii=False))
        falsification: Falsification = f.final_output
        record["falsification"] = falsification.model_dump()
        a = await Runner.run(AUDITOR, json.dumps({"claim": claim, "formalization": record["formalization"],
            "hypotheses": record["hypotheses"], "evidence": record["evidence_assessment"],
            "falsification": record["falsification"], "verification": {"experiment": experiment, "smt": smt}},
            ensure_ascii=False))
        audit: Audit = a.final_output
        record["independent_audit"] = audit.model_dump()
        v = await Runner.run(REFEREE, json.dumps(record, ensure_ascii=False))
        verdict: Verdict = v.final_output
        record["verdict"] = verdict.model_dump()
    record["metadata"] = {"topos_version": __version__, "created_at": datetime.now(timezone.utc).isoformat(),
        "model": os.getenv("TOPOS_MODEL", "gpt-4.1-mini"), "status": "unverified_analysis",
        "limitations": ["Agent analysis may contain errors and must be independently checked.",
        "Web sources may be incomplete, inaccessible, outdated, or misinterpreted.",
        "Dataset experiments cover only supplied rows.", "SMT results depend on encoding correctness.",
        "No theorem-prover coverage or scientific validation is implied."]}
    return record

def save_report(report: dict[str, Any], output_dir: str = "runs") -> Path:
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = target / f"topos-{stamp}.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return path
