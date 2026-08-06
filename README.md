# Maritime IT Support Readiness Checker

[![CI](https://github.com/Praharsh-Projects/maritime-it-support-readiness-checker/actions/workflows/ci.yml/badge.svg)](https://github.com/Praharsh-Projects/maritime-it-support-readiness-checker/actions/workflows/ci.yml)

An offline Python learning lab for reviewing synthetic office and vessel IT-support snapshots. It turns endpoint, network, printer, server, backup, inventory, and Microsoft 365-style export data into deterministic findings and an escalation-ready evidence bundle.

This project demonstrates structured reasoning and documentation, not production administration. It never connects to Windows, Microsoft 365, Microsoft Graph, a printer, a network appliance, or a backup platform.

## What it checks

- Windows endpoint posture: patch age, pending reboot, Defender status/signature age, BitLocker state, and free disk space.
- IPv4 basics: address/prefix/gateway consistency, declared VLAN membership, DNS presence, and duplicate addresses.
- Printer readiness: availability, queue depth, driver inventory, and network configuration.
- Routers, switches, and firewalls: firmware-review age and configuration-backup age.
- Servers and backups: critical services, last-successful-backup age versus RPO, and restore-test age.
- Microsoft 365-style users: UPN structure, account/employment state, usage location, expected licences, assignment error states, and MFA registration.
- Joiner, mover, leaver, and licence-change requests: a review-only action plan with mandatory approval gates and `execution_authorized=false`.

The included fixture has seven synthetic assets and three synthetic users. It intentionally produces 65 check decisions: 45 pass, 5 warn, and 15 fail, including 14 high-or-critical findings. Seeded failures make the escalation path testable instead of presenting an unrealistically clean environment.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'

it-support-check validate \
  --snapshot examples/fixtures/site_snapshot.json \
  --tenant examples/fixtures/tenant_snapshot.json \
  --request examples/fixtures/account_change_request.json

it-support-check assess \
  --snapshot examples/fixtures/site_snapshot.json \
  --tenant examples/fixtures/tenant_snapshot.json \
  --output-dir reports/demo

it-support-check plan-account-change \
  --tenant examples/fixtures/tenant_snapshot.json \
  --request examples/fixtures/account_change_request.json \
  --output reports/demo/account_change_plan.json
```

The assessment command writes:

- `assessment.json` - machine-readable results and summary.
- `assessment.md` - reviewer-friendly finding table.
- `inventory.csv` - normalized asset register.
- `escalation_pack.md` - ordered observations, evidence, and proposed next steps.

## Verification

```bash
ruff format --check .
ruff check .
mypy src tests
pytest --cov=maritime_it_readiness --cov-branch --cov-report=term-missing --cov-fail-under=90
```

GitHub Actions repeats the static analysis, strict typing, tests, schema validation, report generation, and fail-closed plan check. See [the workflow](.github/workflows/ci.yml) and [testing notes](docs/testing.md).

## Design and operational notes

- [Architecture](docs/architecture.md)
- [Support runbook](docs/support-runbook.md)
- [Requirement traceability](docs/traceability.md)
- [Field references](docs/field-reference.md)
- [Evidence boundaries](docs/evidence-boundaries.md)

The field model is based on documented concepts rather than scraped or live data. Microsoft documents `accountEnabled`, `assignedLicenses`, `licenseAssignmentStates`, `usageLocation`, and `userPrincipalName` on the [Graph user resource](https://learn.microsoft.com/en-us/graph/api/resources/user?view=graph-rest-1.0). The documented licence operation is `POST /users/{id|userPrincipalName}/assignLicense`, but this repository emits no such call; see Microsoft's [assignLicense reference](https://learn.microsoft.com/en-us/graph/api/user-assignlicense?view=graph-rest-1.0). Endpoint fields mirror information exposed by [Get-MpComputerStatus](https://learn.microsoft.com/en-us/powershell/module/defender/get-mpcomputerstatus?view=windowsserver2025-ps) and [Get-BitLockerVolume](https://learn.microsoft.com/en-us/powershell/module/bitlocker/get-bitlockervolume?view=windowsserver2025-ps), but fixtures are manually authored JSON.

## Evidence boundary

What this repository demonstrates:

- strict data contracts and deterministic troubleshooting rules;
- basic interpretation of Windows, Microsoft 365, IPv4, printer, server, and backup fields;
- inventory normalization, evidence capture, prioritization, escalation, testing, and documentation;
- a fail-closed approach to privileged account-change planning.

What it does **not** demonstrate:

- physical installation/configuration of computers, laptops, printers, switches, routers, or firewalls;
- live help-desk support, user communication, ticket ownership, or SLA performance;
- Windows administration, PowerShell execution, Active Directory, Group Policy, Intune, Entra, or Microsoft 365 tenant administration;
- live Microsoft Graph authentication or mutations;
- production on-premises/cloud infrastructure, backups, restore testing, monitoring, or incident response;
- work on a real vessel or access to real company/customer data.

All names, addresses, tickets, users, and systems are fictional. See [the complete boundary statement](docs/evidence-boundaries.md).

## License

MIT
