"""Execution harness for independently reviewed TOPOS acceptance cases.

This runner records investigations; it does not score them or submit native
verification jobs. REMETHEON remains the authority for any native replay.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Awaitable, Callable

from . import __version__
from .orchestrator import investigate

CASE_SCHEMA = "topos-acceptance-case/v1"
SET_SCHEMA = "topos-acceptance-case-set/v1"
MANIFEST_SCHEMA = "topos-execution-manifest/v1"
_STATUSES = {"supported", "refuted", "inconclusive", "abstain"}
_CASE_FIELDS = {
    "schema", "case_id", "claim", "domain", "expected_status",
    "expected_counterexamples", "label_notes", "label_status",
    "native_verification_required",
}


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def load_reviewed_case_set(path: str | Path) -> dict[str, Any]:
    """Load a complete, approved case set; draft labels block the whole run."""
    source = Path(path)
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot load case set: {exc}") from exc
    if type(payload) is not dict or set(payload) != {
        "schema", "set_id", "status", "review_policy", "cases"
    }:
        raise ValueError("invalid acceptance case-set envelope")
    if payload["schema"] != SET_SCHEMA or payload["status"] != "approved":
        raise ValueError("case set must use the supported schema and approved status")
    if type(payload["set_id"]) is not str or not payload["set_id"].strip():
        raise ValueError("invalid case-set identity")
    if type(payload["review_policy"]) is not str or not payload["review_policy"].strip():
        raise ValueError("review policy is required")
    cases = payload["cases"]
    if type(cases) is not list or not cases:
        raise ValueError("case set must contain at least one case")
    seen: set[str] = set()
    for case in cases:
        if type(case) is not dict or set(case) != _CASE_FIELDS:
            raise ValueError("invalid acceptance case envelope")
        if case["schema"] != CASE_SCHEMA:
            raise ValueError("unsupported acceptance case schema")
        case_id = case["case_id"]
        if type(case_id) is not str or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,159}", case_id):
            raise ValueError("invalid case_id")
        if case_id in seen:
            raise ValueError(f"duplicate case_id: {case_id}")
        seen.add(case_id)
        for field in ("claim", "domain", "label_notes"):
            if type(case[field]) is not str or not case[field].strip():
                raise ValueError(f"invalid {field} for {case_id}")
        if case["expected_status"] not in _STATUSES:
            raise ValueError(f"invalid expected_status for {case_id}")
        findings = case["expected_counterexamples"]
        if type(findings) is not list or any(type(x) is not str or not x.strip() for x in findings):
            raise ValueError(f"invalid expected_counterexamples for {case_id}")
        if case["label_status"] != "reviewed":
            raise ValueError(f"case {case_id} has not been independently reviewed")
        if type(case["native_verification_required"]) is not bool:
            raise ValueError(f"invalid native_verification_required for {case_id}")
    return payload


async def run_reviewed_case_set(
    case_set_path: str | Path,
    output_dir: str | Path,
    *,
    investigator: Callable[..., Awaitable[dict[str, Any]]] = investigate,
    web_search: bool = True,
) -> dict[str, Any]:
    """Run each reviewed case once and write immutable per-run JSON records.

    Expected labels are retained as review metadata only. This function does
    not evaluate model correctness, claim calibration, or submit verification.
    """
    case_set = load_reviewed_case_set(case_set_path)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    manifest: dict[str, Any] = {
        "schema": MANIFEST_SCHEMA,
        "run_set_id": str(uuid.uuid4()),
        "case_set_id": case_set["set_id"],
        "case_set_sha256": _sha256(_canonical(case_set)),
        "topos_runner_version": __version__,
        "started_at": started,
        "status": "running",
        "runs": [],
        "scoring_performed": False,
        "native_verification_submitted": False,
    }
    for case in case_set["cases"]:
        report = await investigator(
            claim=case["claim"], domain=case["domain"], web_search=web_search,
        )
        if type(report) is not dict or report.get("claim") != case["claim"]:
            raise ValueError(f"investigator returned an invalid report for {case['case_id']}")
        report_text = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)
        report_hash = _sha256(_canonical(report))
        run_id = str(uuid.uuid4())
        report_name = f"{case['case_id']}-{run_id}.json"
        report_path = destination / report_name
        report_path.write_text(report_text + "\n", encoding="utf-8")
        metadata = report.get("metadata") if type(report.get("metadata")) is dict else {}
        manifest["runs"].append({
            "run_id": run_id,
            "case_id": case["case_id"],
            "claim_sha256": _sha256(case["claim"]),
            "report_file": report_name,
            "report_sha256": report_hash,
            "topos_version": metadata.get("topos_version", __version__),
            "model": metadata.get("model", "unknown"),
            "created_at": metadata.get("created_at"),
            "label_status_at_execution": case["label_status"],
            "expected_status_recorded_not_scored": case["expected_status"],
            "native_verification_required": case["native_verification_required"],
            "native_verification_status": "not_submitted",
        })
    manifest["status"] = "completed"
    manifest["completed_at"] = datetime.now(timezone.utc).isoformat()
    manifest_path = destination / f"manifest-{manifest['run_set_id']}.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    manifest["manifest_file"] = manifest_path.name
    return manifest
