"""Fail-closed Microsoft 365 account-change planning."""

from __future__ import annotations

from maritime_it_readiness.models import (
    AccountChangeRequest,
    GuardedChangePlan,
    PlannedAction,
    TenantSnapshot,
)


def _action(
    sequence: int,
    action: str,
    target: str,
    reason: str,
    *,
    reversible: bool,
) -> PlannedAction:
    return PlannedAction(
        sequence=sequence,
        action=action,
        target=target,
        reason=reason,
        reversible=reversible,
        requires_approval=True,
        live_command_emitted=False,
    )


def build_change_plan(tenant: TenantSnapshot, request: AccountChangeRequest) -> GuardedChangePlan:
    """Create a review-only plan; this function can never authorise or execute a change."""

    known_user = next(
        (
            user
            for user in tenant.users
            if user.user_principal_name.casefold() == request.user_principal_name.casefold()
        ),
        None,
    )
    actions: list[PlannedAction] = [
        _action(
            1,
            "verify_ticket_and_identity",
            request.ticket_id,
            "Confirm requester, owner, approval, user identity, and business justification.",
            reversible=True,
        )
    ]

    if request.change_type == "joiner":
        actions.append(
            _action(
                len(actions) + 1,
                "create_or_enable_user",
                request.user_principal_name,
                "Prepare the approved joiner account after checking for duplicate identities.",
                reversible=True,
            )
        )
    if request.change_type == "mover":
        actions.append(
            _action(
                len(actions) + 1,
                "review_group_membership",
                request.user_principal_name,
                f"Compare requested groups: {', '.join(request.target_groups) or 'none supplied'}.",
                reversible=True,
            )
        )
    if request.add_licenses or request.remove_licenses:
        actions.append(
            _action(
                len(actions) + 1,
                "review_license_delta",
                request.user_principal_name,
                (
                    f"Add: {', '.join(request.add_licenses) or 'none'}; "
                    f"remove: {', '.join(request.remove_licenses) or 'none'}."
                ),
                reversible=True,
            )
        )
    if request.disable_account:
        actions.append(
            _action(
                len(actions) + 1,
                "disable_account_and_revoke_sessions",
                request.user_principal_name,
                "Prepare the approved leaver containment step before licence/group cleanup.",
                reversible=True,
            )
        )
    actions.append(
        _action(
            len(actions) + 1,
            "validate_and_record",
            request.user_principal_name,
            "Re-read state, capture evidence, update inventory, and close or escalate the ticket.",
            reversible=True,
        )
    )

    user_note = (
        "User appears in the supplied export." if known_user else "User is absent from the export."
    )
    approval_note = (
        f"Approval was recorded from {request.approved_by}; an operator must still perform the "
        "change through an authorised process."
        if request.approved_by
        else "No approval is recorded; every action remains blocked pending authorised approval."
    )
    return GuardedChangePlan(
        schema_version="1.0",
        ticket_id=request.ticket_id,
        tenant_label=tenant.tenant_label,
        user_principal_name=request.user_principal_name,
        change_type=request.change_type,
        approval_status="recorded" if request.approved_by else "pending",
        execution_authorized=False,
        evidence_mode="preview_only",
        actions=actions,
        operator_note=f"{user_note} {approval_note} No live command or Graph request was emitted.",
    )
