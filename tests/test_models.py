"""Strict schema tests."""

import pytest
from pydantic import ValidationError

from maritime_it_readiness.models import AccountChangeRequest, NetworkAttachment, SiteSnapshot


def test_network_attachment_rejects_invalid_ipv4() -> None:
    with pytest.raises(ValidationError, match="Octet 999"):
        NetworkAttachment(
            ipv4="999.1.1.1",
            prefix_length=24,
            gateway="10.0.0.1",
            dns_servers=["1.1.1.1"],
            vlan_id=10,
        )


def test_site_rejects_duplicate_asset_ids(site_snapshot: SiteSnapshot) -> None:
    payload = site_snapshot.model_dump(mode="json")
    payload["printers"][0]["asset_id"] = payload["endpoints"][0]["asset_id"]
    with pytest.raises(ValidationError, match="asset_id values must be unique"):
        SiteSnapshot.model_validate(payload)


def test_leaver_requires_disable_account(change_request: AccountChangeRequest) -> None:
    payload = change_request.model_dump(mode="json")
    payload["disable_account"] = False
    with pytest.raises(ValidationError, match="disable_account=true"):
        AccountChangeRequest.model_validate(payload)


def test_license_change_requires_delta(change_request: AccountChangeRequest) -> None:
    payload = change_request.model_dump(mode="json")
    payload.update(
        {
            "change_type": "license_change",
            "disable_account": False,
            "add_licenses": [],
            "remove_licenses": [],
        }
    )
    with pytest.raises(ValidationError, match="requires add_licenses"):
        AccountChangeRequest.model_validate(payload)


def test_models_reject_unknown_fields(site_snapshot: SiteSnapshot) -> None:
    payload = site_snapshot.model_dump(mode="json")
    payload["untrusted_note"] = "silently accepted"
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        SiteSnapshot.model_validate(payload)
