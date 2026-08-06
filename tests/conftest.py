"""Shared synthetic fixtures."""

from pathlib import Path

import pytest

from maritime_it_readiness.models import AccountChangeRequest, SiteSnapshot, TenantSnapshot

ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "examples" / "fixtures"


@pytest.fixture
def site_snapshot() -> SiteSnapshot:
    return SiteSnapshot.model_validate_json((FIXTURES / "site_snapshot.json").read_text())


@pytest.fixture
def tenant_snapshot() -> TenantSnapshot:
    return TenantSnapshot.model_validate_json((FIXTURES / "tenant_snapshot.json").read_text())


@pytest.fixture
def change_request() -> AccountChangeRequest:
    return AccountChangeRequest.model_validate_json(
        (FIXTURES / "account_change_request.json").read_text()
    )
