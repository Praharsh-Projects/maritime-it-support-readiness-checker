"""Assessment behaviour tests."""

from maritime_it_readiness.checks import run_assessment
from maritime_it_readiness.models import FindingStatus, SiteSnapshot, TenantSnapshot


def test_seeded_assessment_is_deterministic(
    site_snapshot: SiteSnapshot, tenant_snapshot: TenantSnapshot
) -> None:
    report = run_assessment(site_snapshot, tenant_snapshot)
    assert report.evidence_mode == "synthetic_offline"
    assert report.summary.model_dump() == {
        "total": 65,
        "passed": 45,
        "warned": 5,
        "failed": 15,
        "high_or_critical": 14,
    }


def test_seeded_issues_cover_support_domains(
    site_snapshot: SiteSnapshot, tenant_snapshot: TenantSnapshot
) -> None:
    report = run_assessment(site_snapshot, tenant_snapshot)
    open_ids = {
        finding.check_id for finding in report.findings if finding.status != FindingStatus.PASS
    }
    assert {
        "windows.patch_age",
        "windows.bitlocker",
        "network.duplicate_ipv4",
        "printer.availability",
        "network_device.config_backup_age",
        "server.critical_services",
        "backup.rpo",
        "m365.account_state",
        "m365.license_assignment_state",
        "m365.mfa_registration",
    } <= open_ids


def test_bad_gateway_and_vlan_are_detected(
    site_snapshot: SiteSnapshot, tenant_snapshot: TenantSnapshot
) -> None:
    site_snapshot.endpoints[0].network.gateway = "10.99.0.1"
    site_snapshot.endpoints[0].network.vlan_id = 40
    report = run_assessment(site_snapshot, tenant_snapshot)
    failures = {
        finding.check_id
        for finding in report.findings
        if finding.subject == "END-001" and finding.status == FindingStatus.FAIL
    }
    assert "network.gateway_subnet" in failures
    assert "network.vlan_membership" in failures


def test_disabled_defender_is_critical(
    site_snapshot: SiteSnapshot, tenant_snapshot: TenantSnapshot
) -> None:
    site_snapshot.endpoints[0].defender_enabled = False
    report = run_assessment(site_snapshot, tenant_snapshot)
    finding = next(
        item
        for item in report.findings
        if item.subject == "END-001" and item.check_id == "windows.defender_enabled"
    )
    assert finding.status == FindingStatus.FAIL
    assert finding.severity == "critical"
