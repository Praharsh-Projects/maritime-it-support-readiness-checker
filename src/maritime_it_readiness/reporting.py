"""Human-readable and machine-readable report generation."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from maritime_it_readiness.models import AssessmentReport, FindingStatus, SiteSnapshot


def _write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n")


def assessment_markdown(report: AssessmentReport) -> str:
    lines = [
        "# Synthetic IT support readiness assessment",
        "",
        f"- Site: {report.site_name}",
        f"- Tenant label: {report.tenant_label}",
        f"- Evidence mode: {report.evidence_mode}",
        f"- Checks: {report.summary.total}",
        f"- Pass: {report.summary.passed}",
        f"- Warn: {report.summary.warned}",
        f"- Fail: {report.summary.failed}",
        f"- High or critical open findings: {report.summary.high_or_critical}",
        "",
        "## Findings",
        "",
        "| Status | Severity | Check | Subject | Evidence |",
        "|---|---|---|---|---|",
    ]
    for finding in report.findings:
        safe_evidence = finding.evidence.replace("|", "/")
        lines.append(
            f"| {finding.status} | {finding.severity} | {finding.check_id} | "
            f"{finding.subject} | {safe_evidence} |"
        )
    lines.extend(
        [
            "",
            "> This report is generated from synthetic offline fixtures. It is not proof of live",
            "> Windows, Microsoft 365, printer, network, server, or backup administration.",
            "",
        ]
    )
    return "\n".join(lines)


def escalation_markdown(report: AssessmentReport) -> str:
    open_findings = [finding for finding in report.findings if finding.status != FindingStatus.PASS]
    lines = [
        "# Escalation pack - synthetic exercise",
        "",
        f"Site: {report.site_name}",
        f"Open findings: {len(open_findings)}",
        "",
        "## Triage order",
        "",
    ]
    for index, finding in enumerate(open_findings, start=1):
        lines.extend(
            [
                f"### {index}. [{finding.severity}] {finding.check_id} - {finding.subject}",
                "",
                f"- Observation: {finding.message}",
                f"- Evidence: `{finding.evidence}`",
                f"- Proposed next step: {finding.remediation}",
                "- Operator decision: pending",
                "",
            ]
        )
    lines.extend(
        [
            "## Evidence boundary",
            "",
            "No live action was taken. A real escalation must include timestamps, ticket ID,",
            "affected users/services, logs or screenshots, attempted safe checks, impact,",
            "and owner.",
            "",
        ]
    )
    return "\n".join(lines)


def write_inventory_csv(snapshot: SiteSnapshot, path: Path) -> None:
    fields = ["asset_id", "asset_type", "name", "location", "ipv4", "vlan_id", "platform"]
    rows: list[dict[str, object]] = []
    rows.extend(
        {
            "asset_id": asset.asset_id,
            "asset_type": asset.device_type,
            "name": asset.hostname,
            "location": asset.location,
            "ipv4": asset.network.ipv4,
            "vlan_id": asset.network.vlan_id,
            "platform": asset.os_name,
        }
        for asset in snapshot.endpoints
    )
    rows.extend(
        {
            "asset_id": asset.asset_id,
            "asset_type": "printer",
            "name": asset.name,
            "location": asset.location,
            "ipv4": asset.network.ipv4,
            "vlan_id": asset.network.vlan_id,
            "platform": "network_printer",
        }
        for asset in snapshot.printers
    )
    rows.extend(
        {
            "asset_id": asset.asset_id,
            "asset_type": asset.device_type,
            "name": asset.name,
            "location": asset.location,
            "ipv4": asset.network.ipv4,
            "vlan_id": asset.network.vlan_id,
            "platform": "network_appliance",
        }
        for asset in snapshot.network_devices
    )
    rows.extend(
        {
            "asset_id": asset.asset_id,
            "asset_type": "server",
            "name": asset.hostname,
            "location": asset.location,
            "ipv4": asset.network.ipv4,
            "vlan_id": asset.network.vlan_id,
            "platform": asset.platform,
        }
        for asset in snapshot.servers
    )
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_assessment_bundle(
    snapshot: SiteSnapshot,
    report: AssessmentReport,
    output_dir: Path,
) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "assessment.json"
    markdown_path = output_dir / "assessment.md"
    inventory_path = output_dir / "inventory.csv"
    escalation_path = output_dir / "escalation_pack.md"
    _write_json(json_path, report.model_dump(mode="json"))
    markdown_path.write_text(assessment_markdown(report))
    write_inventory_csv(snapshot, inventory_path)
    escalation_path.write_text(escalation_markdown(report))
    return [json_path, markdown_path, inventory_path, escalation_path]
