"""CLI contract tests."""

import json
from pathlib import Path

import pytest

from maritime_it_readiness.cli import main

ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "examples" / "fixtures"


def test_validate_command(capsys: pytest.CaptureFixture[str]) -> None:
    result = main(
        [
            "validate",
            "--snapshot",
            str(FIXTURES / "site_snapshot.json"),
            "--tenant",
            str(FIXTURES / "tenant_snapshot.json"),
            "--request",
            str(FIXTURES / "account_change_request.json"),
        ]
    )
    assert result == 0
    assert "Validated strict synthetic evidence schemas" in capsys.readouterr().out


def test_assess_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    result = main(
        [
            "assess",
            "--snapshot",
            str(FIXTURES / "site_snapshot.json"),
            "--tenant",
            str(FIXTURES / "tenant_snapshot.json"),
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert result == 0
    assert (tmp_path / "assessment.json").exists()
    assert "45 pass, 5 warn, 15 fail" in capsys.readouterr().out


def test_plan_command_is_preview_only(tmp_path: Path) -> None:
    output = tmp_path / "plan.json"
    result = main(
        [
            "plan-account-change",
            "--tenant",
            str(FIXTURES / "tenant_snapshot.json"),
            "--request",
            str(FIXTURES / "account_change_request.json"),
            "--output",
            str(output),
        ]
    )
    payload = json.loads(output.read_text())
    assert result == 0
    assert payload["execution_authorized"] is False


def test_invalid_fixture_exits_two(tmp_path: Path) -> None:
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{}")
    with pytest.raises(SystemExit) as error:
        main(
            [
                "validate",
                "--snapshot",
                str(invalid),
                "--tenant",
                str(FIXTURES / "tenant_snapshot.json"),
            ]
        )
    assert error.value.code == 2
