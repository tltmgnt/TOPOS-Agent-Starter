# TOPOS Agent

A cautious six-specialist Python workflow for claim formalization, rival hypotheses, evidence assessment, falsification, independent audit, and calibrated verdicts. TOPOS uses the OpenAI Agents SDK and writes timestamped JSON reports.

> **Experimental starter:** reports are unverified analysis, not scientific certification, legal advice, or mathematical proof. A fluent verdict is not a reliability guarantee.

## Specialist workflow

1. **Formalizer** — turns a claim into a scoped proposition with definitions and assumptions.
2. **Hypothesis Builder** — generates rival explanations and discriminating predictions.
3. **Evidence Analyst** — assesses supplied evidence and can search the web using the SDK hosted web-search tool.
4. **Falsifier** — looks for counterexamples, boundary cases, and disconfirming tests.
5. **Independent Auditor** — checks unsupported conclusions and hidden assumptions.
6. **Verdict Referee** — returns supported, refuted, inconclusive, or abstain with calibrated confidence.

The orchestrator runs specialists sequentially inside an SDK trace. Reports preserve each stage, verification outputs, timestamps, model configuration, and limitations.

## Requirements and installation

Python 3.10+, an OpenAI API key, and a model identifier enabled for your API account.

```bash
git clone https://github.com/tltmgnt/TOPOS-Agent-Starter.git
cd TOPOS-Agent-Starter
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e .
cp .env.example .env
```

Add your API key to `.env`, and set `TOPOS_MODEL` to an available model. Never commit `.env`.

## Run

```bash
topos run --claim "Every connected finite graph has a spanning tree" --domain mathematical
```

Or use `python -m topos.cli` with the same arguments. JSON reports are saved under `runs/`. Hosted web search is enabled by default; add `--no-web-search` to disable it.

## Supply evidence

JSON evidence format:

```json
{"evidence":[{"statement":"A directly observed result","source":"https://example.org/paper","source_type":"paper","caveats":["Small sample"]}]}
```

CSV is also accepted. Use `--evidence-file path/to/evidence.json`. Supplied evidence is assessed, not treated as independently verified fact.

## Bounded dataset experiments

Create JSON with an expression and rows:

```json
{"expression":"score >= 80 and passed == True","rows":[{"score":91,"passed":true},{"score":72,"passed":true}]}
```

Run with `--experiment experiment.json`. The evaluator permits arithmetic, comparisons, boolean operators, constants, lists/tuples, and row-field names. It rejects calls, attributes, indexing, imports, and arbitrary Python execution. Results cover only supplied rows and cannot prove universal claims.

## Optional SMT solver

Install Z3 with `pip install -e ".[verification]"`, then pass `--smt2 proof_obligation.smt2`. The SMT-LIB2 file must encode axioms plus the **negation of the conjecture**. UNSAT means the encoding is inconsistent and is a proof only if the encoding faithfully represents the proposition and assumptions. SAT returns a model to inspect as a possible counterexample; UNKNOWN is inconclusive. TOPOS does not translate natural language into formal theorems automatically.

## Development

```bash
pip install -e ".[dev,verification]"
pytest
```

Starter prompt cases are in `benchmarks/cases.jsonl`; they are not a validated benchmark or model score. Build a reviewed gold set before using them to compare reliability.

## Reviewed acceptance-case execution

A sequential execution harness is available for independently reviewed case sets:

```bash
topos benchmark --cases benchmarks/approved-cases.json --review-manifest benchmarks/approved-cases.reviews.json --output-dir benchmark-runs
```

The runner requires two distinct reviewer approvals per case, rejects draft/review-queue labels, records one report per case plus a provenance manifest, and deliberately does not score results or submit native verification. Review attestations are audit metadata, not authenticated signatures. See [docs/BENCHMARK_EXECUTION.md](docs/BENCHMARK_EXECUTION.md). The mathematical case file in the REMETHEON integration PR remains a draft review queue and is not yet eligible for execution.

## Architecture

- `agents.py` — typed specialist definitions and web-search capability
- `orchestrator.py` — sequential workflow and SDK tracing
- `models.py` — Pydantic contracts
- `verification.py` — evidence loading, bounded experiments, optional Z3
- `safe_eval.py` — restricted expression evaluator
- `cli.py` — command-line interface

## Evidence provenance

Every report now includes an `evidence_provenance` ledger with content fingerprints, capture timestamps, source URL syntax status, and an explicit `not_independently_verified` marker. These fields improve traceability; they do not verify that sources are reachable, authentic, current, or supportive. See [docs/PROVENANCE.md](docs/PROVENANCE.md).

## Limitations

Web retrieval may be incomplete or misinterpreted. No private dataset, instrument, or live experiment integration is included. Dataset checks are finite. SMT results depend on the correctness of the user-authored encoding. No benchmark results are claimed. Model outputs can be wrong or omit relevant evidence; independently verify consequential conclusions.

## License

Apache-2.0. See [LICENSE](LICENSE).

## Optional REMETHEON handoff

TOPOS can run its six live OpenAI Agents SDK specialists and hand the completed
typed report to REMETHEON for schema validation and durable research-memory
storage. This adapter is optional; both projects must be importable in the same
Python environment, and the caller supplies the existing REMETHEON memory
instance.

```python
from remetheon.memory.theorem_memory import TheoremMemory
from topos.integrations.remetheon import investigate_and_persist

import asyncio

async def main():
    memory = TheoremMemory("research.sqlite")
    try:
        return await investigate_and_persist(
            "Every connected finite graph has a spanning tree",
            domain="mathematics",
            memory=memory,
            web_search=True,
        )
    finally:
        memory.close()

result = asyncio.run(main())
```

The report and all six specialist artifacts are stored in REMETHEON's existing
SQLite memory database. The handoff remains labeled `agent_analysis_only`.
To request mathematical replay, callers must additionally pass both an
existing `UnifiedResearch` queue and an explicit native verification target;
the adapter never translates prose into a theorem or marks an agent verdict as
proved. See the REMETHEON integration guide for verification boundaries.
