import json

import pytest

from topos.benchmark_runner import load_reviewed_case_set, run_reviewed_case_set


def make_case(case_id="case-1", label_status="reviewed"):
    return {
        "schema": "topos-acceptance-case/v1",
        "case_id": case_id,
        "claim": "Every prime greater than 2 is odd.",
        "domain": "number_theory",
        "expected_status": "supported",
        "expected_counterexamples": [],
        "label_notes": "Reviewed independently against elementary number theory.",
        "label_status": label_status,
        "native_verification_required": True,
    }


def make_set(cases, status="approved"):
    return {
        "schema": "topos-acceptance-case-set/v1",
        "set_id": "reviewed-smoke-set",
        "status": status,
        "review_policy": "Independent reviewer approval is required.",
        "cases": cases,
    }


def write_set(tmp_path, payload):
    path = tmp_path / "cases.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_draft_or_review_queue_is_rejected_before_execution(tmp_path):
    path = write_set(tmp_path, make_set([make_case(label_status="draft")], status="review_queue"))
    with pytest.raises(ValueError, match="approved status"):
        load_reviewed_case_set(path)


def test_approved_set_still_rejects_any_unreviewed_case(tmp_path):
    path = write_set(tmp_path, make_set([
        make_case("reviewed"),
        make_case("draft", label_status="draft"),
    ]))
    with pytest.raises(ValueError, match="not been independently reviewed"):
        load_reviewed_case_set(path)


def test_duplicate_case_ids_are_rejected(tmp_path):
    path = write_set(tmp_path, make_set([make_case(), make_case()]))
    with pytest.raises(ValueError, match="duplicate case_id"):
        load_reviewed_case_set(path)


@pytest.mark.asyncio
async def test_runner_records_reports_without_scoring_or_submitting(tmp_path):
    path = write_set(tmp_path, make_set([make_case()]))
    calls = []

    async def fake_investigator(**kwargs):
        calls.append(kwargs)
        return {
            "claim": kwargs["claim"],
            "domain": kwargs["domain"],
            "verdict": {"status": "supported", "confidence": "moderate"},
            "metadata": {
                "topos_version": "test-version",
                "model": "test-model",
                "created_at": "2026-01-01T00:00:00+00:00",
            },
        }

    output = tmp_path / "runs"
    manifest = await run_reviewed_case_set(
        path, output, investigator=fake_investigator, web_search=False,
    )

    assert len(calls) == 1
    assert calls[0]["web_search"] is False
    assert manifest["status"] == "completed"
    assert manifest["scoring_performed"] is False
    assert manifest["native_verification_submitted"] is False
    assert manifest["runs"][0]["model"] == "test-model"
    assert manifest["runs"][0]["native_verification_status"] == "not_submitted"
    assert (output / manifest["runs"][0]["report_file"]).is_file()
    assert (output / manifest["manifest_file"]).is_file()


@pytest.mark.asyncio
async def test_invalid_investigator_report_is_rejected(tmp_path):
    path = write_set(tmp_path, make_set([make_case()]))

    async def fake_investigator(**kwargs):
        return {"claim": "a different claim"}

    with pytest.raises(ValueError, match="invalid report"):
        await run_reviewed_case_set(path, tmp_path / "runs", investigator=fake_investigator)
