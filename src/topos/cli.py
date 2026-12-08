"""TOPOS command-line interface."""
import argparse
import asyncio
import os
import sys
from dotenv import load_dotenv


def _check_model_configuration(parser: argparse.ArgumentParser) -> None:
    if not os.getenv("OPENAI_API_KEY"):
        parser.error("OPENAI_API_KEY is required in .env or environment.")
    if not os.getenv("TOPOS_MODEL"):
        print(
            "TOPOS_MODEL not set; using gpt-4.1-mini. "
            "Set a model available to your API account.",
            file=sys.stderr,
        )


def main() -> None:
    load_dotenv()
    from .orchestrator import investigate, save_report

    parser = argparse.ArgumentParser(
        prog="topos", description="Run a cautious TOPOS investigation."
    )
    sub = parser.add_subparsers(dest="command")

    run = sub.add_parser("run", help="Investigate a claim.")
    run.add_argument("--claim", required=True)
    run.add_argument("--domain", default="general")
    run.add_argument("--evidence-file", help="JSON or CSV evidence supplied by the user.")
    run.add_argument("--experiment", help="JSON file with a predicate expression and rows.")
    run.add_argument("--smt2", help="SMT-LIB2 file encoding axioms and the negated conjecture.")
    run.add_argument("--output-dir", default="runs")
    run.add_argument("--no-web-search", action="store_true")

    benchmark = sub.add_parser(
        "benchmark", help="Execute an independently reviewed acceptance case set."
    )
    benchmark.add_argument("--cases", required=True, help="Approved case-set JSON file.")
    benchmark.add_argument("--review-manifest", required=True, help="Two-reviewer attestation JSON file.")
    benchmark.add_argument("--output-dir", default="benchmark-runs")
    benchmark.add_argument("--no-web-search", action="store_true")

    args_list = sys.argv[1:]
    if args_list and args_list[0] not in ("run", "benchmark", "-h", "--help"):
        args_list.insert(0, "run")
    args = parser.parse_args(args_list)

    if args.command == "benchmark":
        _check_model_configuration(parser)
        from .benchmark_runner import run_reviewed_case_set

        manifest = asyncio.run(
            run_reviewed_case_set(
                args.cases,
                args.output_dir,
                review_manifest_path=args.review_manifest,
                web_search=not args.no_web_search,
            )
        )
        print(f"Manifest: {args.output_dir}/{manifest['manifest_file']}")
        print(f"Cases executed: {len(manifest['runs'])}")
        print("Scoring: not performed; native verification: not submitted")
        return

    if args.command != "run":
        parser.print_help()
        raise SystemExit(2)

    _check_model_configuration(parser)
    report = asyncio.run(
        investigate(
            args.claim,
            args.domain,
            args.evidence_file,
            args.experiment,
            args.smt2,
            not args.no_web_search,
        )
    )
    path = save_report(report, args.output_dir)
    print(f"Report: {path}")
    print(f"Verdict: {report['verdict']['status']} ({report['verdict']['confidence']})")


if __name__ == "__main__":
    main()
