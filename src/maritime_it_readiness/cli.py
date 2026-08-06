"""Command-line interface for the offline readiness checker."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from maritime_it_readiness.change_plan import build_change_plan
from maritime_it_readiness.checks import run_assessment
from maritime_it_readiness.models import AccountChangeRequest, SiteSnapshot, TenantSnapshot
from maritime_it_readiness.reporting import write_assessment_bundle

ModelT = TypeVar("ModelT", bound=BaseModel)


def _load_model(path: Path, model: type[ModelT]) -> ModelT:
    return model.model_validate_json(path.read_text())


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="it-support-check",
        description="Validate synthetic maritime office and vessel IT support evidence.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="Validate fixture schemas only.")
    validate.add_argument("--snapshot", type=Path, required=True)
    validate.add_argument("--tenant", type=Path, required=True)
    validate.add_argument("--request", type=Path)

    assess = subparsers.add_parser("assess", help="Run checks and write an evidence bundle.")
    assess.add_argument("--snapshot", type=Path, required=True)
    assess.add_argument("--tenant", type=Path, required=True)
    assess.add_argument("--output-dir", type=Path, required=True)

    plan = subparsers.add_parser(
        "plan-account-change", help="Create a fail-closed, preview-only account-change plan."
    )
    plan.add_argument("--tenant", type=Path, required=True)
    plan.add_argument("--request", type=Path, required=True)
    plan.add_argument("--output", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            _load_model(args.snapshot, SiteSnapshot)
            _load_model(args.tenant, TenantSnapshot)
            if args.request:
                _load_model(args.request, AccountChangeRequest)
            print("Validated strict synthetic evidence schemas.")
            return 0

        if args.command == "assess":
            snapshot = _load_model(args.snapshot, SiteSnapshot)
            tenant = _load_model(args.tenant, TenantSnapshot)
            report = run_assessment(snapshot, tenant)
            paths = write_assessment_bundle(snapshot, report, args.output_dir)
            print(
                f"Assessment: {report.summary.passed} pass, {report.summary.warned} warn, "
                f"{report.summary.failed} fail; wrote {len(paths)} files to {args.output_dir}."
            )
            return 0

        if args.command == "plan-account-change":
            tenant = _load_model(args.tenant, TenantSnapshot)
            request = _load_model(args.request, AccountChangeRequest)
            plan = build_change_plan(tenant, request)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(plan.model_dump(mode="json"), indent=2, sort_keys=True) + "\n"
            )
            print(f"Wrote preview-only change plan to {args.output}; execution_authorized=false.")
            return 0
    except (OSError, ValidationError, json.JSONDecodeError) as exc:
        parser.exit(2, f"error: {exc}\n")
    parser.error("unsupported command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
