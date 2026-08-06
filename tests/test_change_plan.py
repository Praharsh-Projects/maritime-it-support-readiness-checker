"""Fail-closed account-plan tests."""

from maritime_it_readiness.change_plan import build_change_plan
from maritime_it_readiness.models import AccountChangeRequest, TenantSnapshot


def test_pending_plan_never_authorises_execution(
    tenant_snapshot: TenantSnapshot, change_request: AccountChangeRequest
) -> None:
    plan = build_change_plan(tenant_snapshot, change_request)
    assert plan.approval_status == "pending"
    assert plan.execution_authorized is False
    assert plan.evidence_mode == "preview_only"
    assert all(action.live_command_emitted is False for action in plan.actions)
    assert {action.action for action in plan.actions} >= {
        "verify_ticket_and_identity",
        "review_license_delta",
        "disable_account_and_revoke_sessions",
        "validate_and_record",
    }


def test_recorded_approval_still_does_not_authorise_execution(
    tenant_snapshot: TenantSnapshot, change_request: AccountChangeRequest
) -> None:
    request = change_request.model_copy(update={"approved_by": "synthetic.manager@example.test"})
    plan = build_change_plan(tenant_snapshot, request)
    assert plan.approval_status == "recorded"
    assert plan.execution_authorized is False
    assert "operator must still perform" in plan.operator_note


def test_joiner_and_mover_actions(tenant_snapshot: TenantSnapshot) -> None:
    joiner = AccountChangeRequest(
        schema_version="1.0",
        ticket_id="IT-3001",
        change_type="joiner",
        user_principal_name="new.user@contoso.example",
        requested_by="synthetic.hr@contoso.example",
        justification="Synthetic joiner practice request",
        add_licenses=["M365_BUSINESS_PREMIUM"],
    )
    joiner_plan = build_change_plan(tenant_snapshot, joiner)
    assert "create_or_enable_user" in {action.action for action in joiner_plan.actions}
    assert "User is absent" in joiner_plan.operator_note

    mover = joiner.model_copy(
        update={
            "change_type": "mover",
            "user_principal_name": "anna.operations@contoso.example",
            "target_groups": ["Vessel-Operations"],
        }
    )
    mover_plan = build_change_plan(tenant_snapshot, mover)
    assert "review_group_membership" in {action.action for action in mover_plan.actions}
    assert "User appears" in mover_plan.operator_note
