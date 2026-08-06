"""Deterministic checks over synthetic support snapshots."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from ipaddress import IPv4Address, IPv4Network

from maritime_it_readiness.models import (
    AssessmentReport,
    AssessmentSummary,
    Endpoint,
    Finding,
    FindingStatus,
    NetworkAttachment,
    Severity,
    SiteSnapshot,
    TenantSnapshot,
)


def _finding(
    check_id: str,
    category: str,
    subject: str,
    ok: bool,
    message: str,
    evidence: str,
    remediation: str,
    *,
    fail_severity: Severity = Severity.MEDIUM,
    warning: bool = False,
) -> Finding:
    status = FindingStatus.PASS if ok else (FindingStatus.WARN if warning else FindingStatus.FAIL)
    severity = Severity.INFO if ok else fail_severity
    return Finding(
        check_id=check_id,
        category=category,
        subject=subject,
        status=status,
        severity=severity,
        message=message,
        evidence=evidence,
        remediation=remediation,
    )


def _endpoint_findings(endpoint: Endpoint) -> list[Finding]:
    findings = [
        _finding(
            "windows.patch_age",
            "windows_endpoint",
            endpoint.asset_id,
            endpoint.patch_age_days <= 30,
            "Windows patch age is within the 30-day learning threshold.",
            f"patch_age_days={endpoint.patch_age_days}",
            "Review update policy, install approved updates, and record restart requirements.",
            fail_severity=Severity.HIGH,
        ),
        _finding(
            "windows.reboot_pending",
            "windows_endpoint",
            endpoint.asset_id,
            not endpoint.reboot_pending,
            "No pending reboot is reported.",
            f"reboot_pending={str(endpoint.reboot_pending).lower()}",
            "Coordinate a maintenance window, restart the endpoint, and recheck its state.",
            warning=True,
        ),
        _finding(
            "windows.defender_enabled",
            "windows_endpoint",
            endpoint.asset_id,
            endpoint.defender_enabled,
            "Microsoft Defender is reported enabled.",
            f"defender_enabled={str(endpoint.defender_enabled).lower()}",
            "Escalate to the security owner and restore the approved endpoint protection policy.",
            fail_severity=Severity.CRITICAL,
        ),
        _finding(
            "windows.defender_signature_age",
            "windows_endpoint",
            endpoint.asset_id,
            endpoint.defender_signature_age_hours <= 48,
            "Defender signature age is within the 48-hour learning threshold.",
            f"defender_signature_age_hours={endpoint.defender_signature_age_hours}",
            "Trigger an approved signature update and investigate update-channel failures.",
            fail_severity=Severity.HIGH,
        ),
        _finding(
            "windows.disk_free",
            "windows_endpoint",
            endpoint.asset_id,
            endpoint.disk_free_percent >= 15,
            "Free disk space meets the 15 percent learning threshold.",
            f"disk_free_percent={endpoint.disk_free_percent:.1f}",
            "Identify safe cleanup candidates and escalate storage expansion if required.",
            warning=True,
        ),
    ]
    if endpoint.device_type == "laptop":
        findings.append(
            _finding(
                "windows.bitlocker",
                "windows_endpoint",
                endpoint.asset_id,
                endpoint.bitlocker_protection == "on",
                "Laptop volume protection is reported on.",
                f"bitlocker_protection={endpoint.bitlocker_protection}",
                "Escalate before enabling encryption and verify recovery-key custody.",
                fail_severity=Severity.HIGH,
            )
        )
    return findings


def _network_findings(
    subject: str,
    attachment: NetworkAttachment,
    vlan_networks: dict[int, IPv4Network],
) -> list[Finding]:
    configured = IPv4Network(f"{attachment.ipv4}/{attachment.prefix_length}", strict=False)
    gateway_in_subnet = IPv4Address(attachment.gateway) in configured
    expected = vlan_networks.get(attachment.vlan_id)
    address_in_vlan = expected is not None and IPv4Address(attachment.ipv4) in expected
    return [
        _finding(
            "network.gateway_subnet",
            "network",
            subject,
            gateway_in_subnet,
            "Default gateway is in the configured endpoint subnet.",
            f"address={attachment.ipv4}/{attachment.prefix_length}; gateway={attachment.gateway}",
            "Confirm the address, prefix, gateway, and approved VLAN configuration.",
            fail_severity=Severity.HIGH,
        ),
        _finding(
            "network.vlan_membership",
            "network",
            subject,
            address_in_vlan,
            "Address belongs to the declared VLAN network.",
            f"address={attachment.ipv4}; vlan_id={attachment.vlan_id}; expected={expected}",
            "Review switch-port/VLAN assignment and the asset inventory before changing either.",
            fail_severity=Severity.HIGH,
        ),
    ]


def _all_networked_assets(snapshot: SiteSnapshot) -> Iterable[tuple[str, NetworkAttachment]]:
    for endpoint in snapshot.endpoints:
        yield endpoint.asset_id, endpoint.network
    for printer in snapshot.printers:
        yield printer.asset_id, printer.network
    for device in snapshot.network_devices:
        yield device.asset_id, device.network
    for server in snapshot.servers:
        yield server.asset_id, server.network


def _site_findings(snapshot: SiteSnapshot) -> list[Finding]:
    findings: list[Finding] = []
    vlan_networks = {vlan.vlan_id: IPv4Network(vlan.cidr) for vlan in snapshot.vlans}

    for endpoint in snapshot.endpoints:
        findings.extend(_endpoint_findings(endpoint))

    networked = list(_all_networked_assets(snapshot))
    for subject, attachment in networked:
        findings.extend(_network_findings(subject, attachment, vlan_networks))

    address_counts = Counter(attachment.ipv4 for _, attachment in networked)
    for address, count in sorted(address_counts.items()):
        findings.append(
            _finding(
                "network.duplicate_ipv4",
                "network",
                address,
                count == 1,
                "IPv4 address is unique in the supplied inventory.",
                f"inventory_occurrences={count}",
                "Quarantine the conflict, verify DHCP/static reservations, and update inventory.",
                fail_severity=Severity.CRITICAL,
            )
        )

    for printer in snapshot.printers:
        findings.extend(
            [
                _finding(
                    "printer.availability",
                    "printer",
                    printer.asset_id,
                    printer.status == "online",
                    "Printer is reported online.",
                    f"status={printer.status}",
                    "Check power, link, address reachability, spooler, and device alerts in order.",
                    warning=True,
                ),
                _finding(
                    "printer.queue_depth",
                    "printer",
                    printer.asset_id,
                    printer.queue_depth <= 10,
                    "Print queue is within the learning threshold.",
                    f"queue_depth={printer.queue_depth}",
                    (
                        "Preserve failed-job evidence, clear only approved jobs, and retest "
                        "with one page."
                    ),
                    warning=True,
                ),
                _finding(
                    "printer.driver_present",
                    "printer",
                    printer.asset_id,
                    printer.driver_present,
                    "A printer driver is recorded in the snapshot.",
                    f"driver_present={str(printer.driver_present).lower()}",
                    "Install the approved signed driver and record its version in inventory.",
                    fail_severity=Severity.MEDIUM,
                ),
            ]
        )

    for device in snapshot.network_devices:
        findings.extend(
            [
                _finding(
                    "network_device.firmware_age",
                    "network_device",
                    device.asset_id,
                    device.firmware_age_days <= 365,
                    "Firmware review age is within the one-year learning threshold.",
                    f"firmware_age_days={device.firmware_age_days}",
                    "Review vendor advisories and schedule an approved, rollback-capable update.",
                    warning=True,
                ),
                _finding(
                    "network_device.config_backup_age",
                    "network_device",
                    device.asset_id,
                    device.configuration_backup_age_days <= 30,
                    "Configuration backup age is within the 30-day learning threshold.",
                    f"configuration_backup_age_days={device.configuration_backup_age_days}",
                    "Create an approved encrypted configuration backup and verify retention.",
                    fail_severity=Severity.HIGH,
                ),
            ]
        )

    for server in snapshot.servers:
        stopped = sorted(name for name, running in server.critical_services.items() if not running)
        findings.extend(
            [
                _finding(
                    "server.critical_services",
                    "server",
                    server.asset_id,
                    not stopped,
                    "All declared critical services are reported running.",
                    f"stopped_services={','.join(stopped) if stopped else 'none'}",
                    "Capture logs and dependencies before restarting or escalating the service.",
                    fail_severity=Severity.CRITICAL,
                ),
                _finding(
                    "backup.rpo",
                    "backup",
                    server.asset_id,
                    server.backup_last_success_hours <= server.backup_rpo_hours,
                    "Last successful backup is within the declared recovery point objective.",
                    (
                        f"last_success_hours={server.backup_last_success_hours}; "
                        f"rpo_hours={server.backup_rpo_hours}"
                    ),
                    (
                        "Investigate the failed schedule and escalate before attempting a "
                        "production retry."
                    ),
                    fail_severity=Severity.CRITICAL,
                ),
                _finding(
                    "backup.restore_test_age",
                    "backup",
                    server.asset_id,
                    server.restore_test_age_days <= 180,
                    "Restore-test evidence is no older than 180 days.",
                    f"restore_test_age_days={server.restore_test_age_days}",
                    "Schedule a controlled restore test with the data and service owners.",
                    fail_severity=Severity.HIGH,
                ),
            ]
        )
    return findings


def _tenant_findings(tenant: TenantSnapshot) -> list[Finding]:
    findings: list[Finding] = []
    for user in tenant.users:
        upn_valid = "@" in user.user_principal_name and " " not in user.user_principal_name
        expected_enabled = user.employment_state == "active"
        missing_licenses = sorted(set(user.expected_licenses) - set(user.assigned_licenses))
        unexpected_licenses = sorted(set(user.assigned_licenses) - set(user.expected_licenses))
        error_states = sorted(
            state.sku_id
            for state in user.license_assignment_states
            if state.state in {"ActiveWithError", "Error"}
        )
        findings.extend(
            [
                _finding(
                    "m365.upn_format",
                    "microsoft_365",
                    user.user_principal_name,
                    upn_valid,
                    "User principal name has a basic email-style structure.",
                    f"user_principal_name={user.user_principal_name}",
                    (
                        "Validate the UPN against the organisation's approved domain and "
                        "naming policy."
                    ),
                ),
                _finding(
                    "m365.account_state",
                    "microsoft_365",
                    user.user_principal_name,
                    user.account_enabled == expected_enabled,
                    "Account state matches the supplied employment state.",
                    (
                        f"employment_state={user.employment_state}; "
                        f"account_enabled={str(user.account_enabled).lower()}"
                    ),
                    "Confirm HR/manager approval and follow the guarded joiner/leaver runbook.",
                    fail_severity=Severity.CRITICAL,
                ),
                _finding(
                    "m365.usage_location",
                    "microsoft_365",
                    user.user_principal_name,
                    not user.assigned_licenses or bool(user.usage_location),
                    "Licensed user has a usage location in the supplied export.",
                    (
                        f"assigned_license_count={len(user.assigned_licenses)}; "
                        f"usage_location={user.usage_location or 'missing'}"
                    ),
                    (
                        "Set the approved usage location before assigning a location-dependent "
                        "licence."
                    ),
                    fail_severity=Severity.HIGH,
                ),
                _finding(
                    "m365.expected_licenses",
                    "microsoft_365",
                    user.user_principal_name,
                    not missing_licenses and not unexpected_licenses,
                    "Assigned licences match the supplied expected set.",
                    (
                        f"missing={','.join(missing_licenses) if missing_licenses else 'none'}; "
                        "unexpected="
                        f"{','.join(unexpected_licenses) if unexpected_licenses else 'none'}"
                    ),
                    (
                        "Confirm entitlement with the owner, then use an approved "
                        "licence-change ticket."
                    ),
                    fail_severity=Severity.HIGH,
                ),
                _finding(
                    "m365.license_assignment_state",
                    "microsoft_365",
                    user.user_principal_name,
                    not error_states,
                    "No error state appears in the supplied licence-assignment evidence.",
                    f"error_skus={','.join(error_states) if error_states else 'none'}",
                    (
                        "Inspect direct/group assignment state and resolve the documented "
                        "licensing error."
                    ),
                    fail_severity=Severity.HIGH,
                ),
                _finding(
                    "m365.mfa_registration",
                    "microsoft_365",
                    user.user_principal_name,
                    not user.mfa_required or user.mfa_registered,
                    "MFA registration matches the supplied role requirement.",
                    (
                        f"mfa_required={str(user.mfa_required).lower()}; "
                        f"mfa_registered={str(user.mfa_registered).lower()}"
                    ),
                    "Escalate through the approved identity process and complete MFA registration.",
                    fail_severity=Severity.CRITICAL,
                ),
            ]
        )
    return findings


def run_assessment(snapshot: SiteSnapshot, tenant: TenantSnapshot) -> AssessmentReport:
    """Run every deterministic check and return an auditable report."""

    findings = [*_site_findings(snapshot), *_tenant_findings(tenant)]
    summary = AssessmentSummary(
        total=len(findings),
        passed=sum(finding.status == FindingStatus.PASS for finding in findings),
        warned=sum(finding.status == FindingStatus.WARN for finding in findings),
        failed=sum(finding.status == FindingStatus.FAIL for finding in findings),
        high_or_critical=sum(
            finding.status != FindingStatus.PASS
            and finding.severity in {Severity.HIGH, Severity.CRITICAL}
            for finding in findings
        ),
    )
    return AssessmentReport(
        schema_version="1.0",
        site_name=snapshot.site_name,
        site_captured_at=snapshot.captured_at,
        tenant_label=tenant.tenant_label,
        tenant_captured_at=tenant.captured_at,
        evidence_mode="synthetic_offline",
        summary=summary,
        findings=findings,
    )
