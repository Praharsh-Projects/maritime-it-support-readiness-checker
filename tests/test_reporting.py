"""Evidence-bundle tests."""

import csv
import json
from pathlib import Path

from maritime_it_readiness.checks import run_assessment
from maritime_it_readiness.models import SiteSnapshot, TenantSnapshot
from maritime_it_readiness.reporting import (
    assessment_markdown,
    escalation_markdown,
    write_assessment_bundle,
)


def test_bundle_contains_machine_and_human_evidence(
    tmp_path: Path, site_snapshot: SiteSnapshot, tenant_snapshot: TenantSnapshot
) -> None:
    report = run_assessment(site_snapshot, tenant_snapshot)
    paths = write_assessment_bundle(site_snapshot, report, tmp_path)
    assert {path.name for path in paths} == {
        "assessment.json",
        "assessment.md",
        "inventory.csv",
        "escalation_pack.md",
    }
    payload = json.loads((tmp_path / "assessment.json").read_text())
    assert payload["summary"]["total"] == 65
    assert payload["evidence_mode"] == "synthetic_offline"

    with (tmp_path / "inventory.csv").open(newline="") as handle:
        inventory = list(csv.DictReader(handle))
    assert len(inventory) == 7
    assert {row["asset_type"] for row in inventory} >= {"laptop", "printer", "firewall"}


def test_markdown_repeats_evidence_boundary(
    site_snapshot: SiteSnapshot, tenant_snapshot: TenantSnapshot
) -> None:
    report = run_assessment(site_snapshot, tenant_snapshot)
    assessment = assessment_markdown(report)
    escalation = escalation_markdown(report)
    assert "synthetic offline fixtures" in assessment
    assert "No live action was taken" in escalation
    assert "[critical]" in escalation
