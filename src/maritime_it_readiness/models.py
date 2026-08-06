"""Strict data contracts for offline support-readiness evidence."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from ipaddress import IPv4Address, IPv4Network
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictModel(BaseModel):
    """Base model that rejects unrecognised evidence fields."""

    model_config = ConfigDict(extra="forbid")


class FindingStatus(StrEnum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class NetworkAttachment(StrictModel):
    ipv4: str
    prefix_length: int = Field(ge=1, le=32)
    gateway: str
    dns_servers: list[str] = Field(min_length=1)
    vlan_id: int = Field(ge=1, le=4094)

    @field_validator("ipv4", "gateway")
    @classmethod
    def valid_ipv4(cls, value: str) -> str:
        IPv4Address(value)
        return value

    @field_validator("dns_servers")
    @classmethod
    def valid_dns_servers(cls, values: list[str]) -> list[str]:
        for value in values:
            IPv4Address(value)
        return values


class VlanDefinition(StrictModel):
    vlan_id: int = Field(ge=1, le=4094)
    name: str = Field(min_length=1)
    cidr: str

    @field_validator("cidr")
    @classmethod
    def valid_cidr(cls, value: str) -> str:
        IPv4Network(value, strict=True)
        return value


class Endpoint(StrictModel):
    asset_id: str
    hostname: str
    device_type: Literal["laptop", "workstation"]
    location: str
    platform: Literal["windows"]
    os_name: str
    os_build: str
    patch_age_days: int = Field(ge=0)
    reboot_pending: bool
    defender_enabled: bool
    defender_signature_age_hours: int = Field(ge=0)
    bitlocker_protection: Literal["on", "off", "not_applicable"]
    disk_free_percent: float = Field(ge=0, le=100)
    network: NetworkAttachment


class Printer(StrictModel):
    asset_id: str
    name: str
    location: str
    status: Literal["online", "offline", "degraded"]
    queue_depth: int = Field(ge=0)
    driver_present: bool
    network: NetworkAttachment


class NetworkDevice(StrictModel):
    asset_id: str
    name: str
    location: str
    device_type: Literal["router", "switch", "firewall"]
    firmware_age_days: int = Field(ge=0)
    configuration_backup_age_days: int = Field(ge=0)
    network: NetworkAttachment


class Server(StrictModel):
    asset_id: str
    hostname: str
    location: str
    platform: Literal["windows_server", "linux"]
    critical_services: dict[str, bool] = Field(min_length=1)
    backup_last_success_hours: int = Field(ge=0)
    backup_rpo_hours: int = Field(gt=0)
    restore_test_age_days: int = Field(ge=0)
    network: NetworkAttachment


class SiteSnapshot(StrictModel):
    schema_version: Literal["1.0"]
    site_name: str
    captured_at: datetime
    vlans: list[VlanDefinition] = Field(min_length=1)
    endpoints: list[Endpoint]
    printers: list[Printer]
    network_devices: list[NetworkDevice]
    servers: list[Server]

    @model_validator(mode="after")
    def unique_asset_ids(self) -> SiteSnapshot:
        ids = [
            *(asset.asset_id for asset in self.endpoints),
            *(asset.asset_id for asset in self.printers),
            *(asset.asset_id for asset in self.network_devices),
            *(asset.asset_id for asset in self.servers),
        ]
        if len(ids) != len(set(ids)):
            raise ValueError("asset_id values must be unique")
        return self


class LicenseAssignmentState(StrictModel):
    sku_id: str
    source: Literal["direct", "group"]
    state: Literal["Active", "ActiveWithError", "Disabled", "Error"]


class TenantUser(StrictModel):
    user_id: str
    display_name: str
    user_principal_name: str
    account_enabled: bool
    employment_state: Literal["active", "leaver"]
    usage_location: str | None = None
    assigned_licenses: list[str]
    expected_licenses: list[str]
    license_assignment_states: list[LicenseAssignmentState]
    mfa_registered: bool
    mfa_required: bool


class TenantSnapshot(StrictModel):
    schema_version: Literal["1.0"]
    tenant_label: str
    captured_at: datetime
    users: list[TenantUser]


class Finding(StrictModel):
    check_id: str
    category: str
    subject: str
    status: FindingStatus
    severity: Severity
    message: str
    evidence: str
    remediation: str


class AssessmentSummary(StrictModel):
    total: int
    passed: int
    warned: int
    failed: int
    high_or_critical: int


class AssessmentReport(StrictModel):
    schema_version: Literal["1.0"]
    site_name: str
    site_captured_at: datetime
    tenant_label: str
    tenant_captured_at: datetime
    evidence_mode: Literal["synthetic_offline"]
    summary: AssessmentSummary
    findings: list[Finding]


class AccountChangeRequest(StrictModel):
    schema_version: Literal["1.0"]
    ticket_id: str
    change_type: Literal["joiner", "mover", "leaver", "license_change"]
    user_principal_name: str
    requested_by: str
    approved_by: str | None = None
    justification: str = Field(min_length=5)
    add_licenses: list[str] = Field(default_factory=list)
    remove_licenses: list[str] = Field(default_factory=list)
    target_groups: list[str] = Field(default_factory=list)
    disable_account: bool = False

    @model_validator(mode="after")
    def validate_change_intent(self) -> AccountChangeRequest:
        if self.change_type == "leaver" and not self.disable_account:
            raise ValueError("leaver requests must set disable_account=true")
        if self.change_type == "license_change" and not (self.add_licenses or self.remove_licenses):
            raise ValueError("license_change requires add_licenses or remove_licenses")
        return self


class PlannedAction(StrictModel):
    sequence: int
    action: str
    target: str
    reason: str
    reversible: bool
    requires_approval: bool
    live_command_emitted: Literal[False] = False


class GuardedChangePlan(StrictModel):
    schema_version: Literal["1.0"]
    ticket_id: str
    tenant_label: str
    user_principal_name: str
    change_type: str
    approval_status: Literal["pending", "recorded"]
    execution_authorized: Literal[False] = False
    evidence_mode: Literal["preview_only"]
    actions: list[PlannedAction]
    operator_note: str
