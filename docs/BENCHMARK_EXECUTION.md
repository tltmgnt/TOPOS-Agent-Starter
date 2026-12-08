# TOPOS reviewed-case execution

The TOPOS CLI can execute a case set only after the set and **every** case have
been independently reviewed. The runner is deliberately an execution and
provenance recorder, not a benchmark scorer.

## Case-set contract

The JSON envelope uses `topos-acceptance-case-set/v1` and contains:

- `set_id`: stable identifier for the reviewed set
- `status`: must be `approved`
- `review_policy`: non-empty description of the independent review process
- `cases`: one or more `topos-acceptance-case/v1` records

Every case must have `label_status: "reviewed"`, a unique safe `case_id`,
an expected disposition, reviewed counterexamples, and an explicit
`native_verification_required` boolean. The runner rejects the entire set
before making model calls if the set is still a review queue or any case is
draft. Approval metadata is an assertion supplied by the maintainer; the
runner does not authenticate reviewer identity or independently validate
the labels.

## Run

After installing TOPOS and configuring the API key/model:

```bash
topos benchmark --cases benchmarks/approved-cases.json --output-dir benchmark-runs
```

Use `--no-web-search` for a run without hosted web retrieval. Each case is
investigated sequentially by the existing six-specialist TOPOS runtime. The
runner writes one JSON report per case and a manifest containing case-set
digest, run IDs, claim/report digests, model/version metadata, timestamps,
and explicit non-submission status for native verification.

## Deliberate boundaries

- The runner does not score expected labels or compute accuracy, recall,
  calibration, or agreement.
- Expected labels are copied into the manifest as review metadata only.
- `native_verification_required` is a requirement flag, not proof that
  verification was run. This runner never creates or enqueues a MathOS target.
- Native verification must be requested separately through the supported
  REMETHEON integration with an explicit native target; queue submission is
  not a successful verification result.
- Report hashes detect accidental changes relative to the recorded digest;
  they do not authenticate the model, source evidence, runner, or filesystem.
- A completed run is still `agent_analysis_only`. TOPOS output is not a
  theorem, scientific certification, or assurance decision.

The REMETHEON mathematical smoke-case file currently remains a review queue.
It must not be passed to this runner until independent reviewers have approved
the case labels and the case-set status has been deliberately promoted.
