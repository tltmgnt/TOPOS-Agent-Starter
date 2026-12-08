# TOPOS reviewed-case execution

The TOPOS CLI executes a case set only after the set and **every** case have
been independently reviewed. The runner is an execution and provenance
recorder, not a benchmark scorer.

## Case-set contract

The JSON envelope uses `topos-acceptance-case-set/v1` and contains:

- `set_id`: stable identifier for the reviewed set
- `status`: must be `approved`
- `review_policy`: non-empty description of the independent review process
- `cases`: one or more `topos-acceptance-case/v1` records

Every case must have `label_status: "reviewed"`, a unique safe `case_id`,
an expected disposition, reviewed counterexamples, and an explicit
`native_verification_required` boolean. The runner rejects the entire set
before model calls if the set remains a review queue or any case is draft.

## Two-reviewer attestation gate

Execution additionally requires a `topos-review-attestation/v1` JSON file.
It binds to the exact canonical case-set SHA-256 and contains, for **each**
case, approval attestations from at least two distinct GitHub usernames.
Each attestation records a decision, rationale, timezone-aware timestamp, and
a GitHub review URL. Duplicate reviewer identities, missing case approvals,
non-approval decisions, and digest mismatches block execution.

Start from [the review-manifest template](../benchmarks/review_manifest.template.json), replace the placeholders, and add one attestation per reviewer per case. Each attestation must include `case_id`, GitHub `reviewer` username, `decision: "approve"`, a substantive `rationale`, the GitHub review URL in `evidence_reference`, and a timezone-aware `reviewed_at` timestamp.

Compute the digest from the final, reviewed case-set JSON (after changing
its status to `approved` and every case label to `reviewed`):

```bash
python -c 'import hashlib,json,pathlib; p=json.loads(pathlib.Path("benchmarks/approved-cases.json").read_text()); s=json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False); print(hashlib.sha256(s.encode("utf-8")).hexdigest())'
```

Paste that digest into `case_set_sha256` in the review manifest. Any subsequent
change to the case-set content requires fresh review attestations and a new
digest.

Example invocation:

```bash
topos benchmark \
  --cases benchmarks/approved-cases.json \
  --review-manifest benchmarks/approved-cases.reviews.json \
  --output-dir benchmark-runs
```

The reviewer manifest is an audit record, not a cryptographic signature.
The runner does not authenticate GitHub identities, fetch or validate review
URLs, prove reviewer independence, or establish that a reviewer is qualified.
A repository maintainer must verify the referenced GitHub approvals and
reviewer independence under the project's governance rules before promoting
the case-set status and labels. Do not self-approve or fabricate attestations.

## Execution records

Each case is investigated sequentially by the existing six-specialist TOPOS
runtime. The runner writes one JSON report per case and a manifest containing
the case-set digest, review-manifest digest, attestation count, run IDs,
claim/report digests, model/version metadata, timestamps, and explicit
non-submission status for native verification.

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
- A completed run remains `agent_analysis_only`. TOPOS output is not a
  theorem, scientific certification, or assurance decision.

The mathematical smoke-case file in the REMETHEON integration PR remains a
review queue. It must not be passed to this runner until each case has two
independent, documented approvals and the final case-set digest is attested.
