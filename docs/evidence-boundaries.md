# Evidence boundaries

## Verified by the repository

- Python source implements strict parsing, checks, reports, and guarded planning.
- Automated tests exercise normal findings, seeded failures, invalid inputs, report output, CLI behavior, and the no-execution invariant.
- The committed fixtures are fictional and reproducible.
- Static analysis and tests can run locally and in the declared GitHub Actions workflow.

## Not verified by the repository

- Any live Windows, Microsoft 365, Entra, Active Directory, Intune, server, cloud, backup, network, printer, or vessel environment.
- Hardware installation, cable/power diagnosis, remote-control tooling, ticket queues, user support, SLA outcomes, production incidents, or privileged access.
- The correctness of exercise thresholds for a particular organisation.
- Recovery of real data or configuration of real security controls.

## Data safety

Names use reserved `.example` domains or obviously fictional labels. RFC 1918 addresses are used for local networks. No credentials, tenant IDs, access tokens, customer data, or production logs belong in this repository.

## Safe extension path

A future live collector would be a separate, reviewed component with least-privilege authentication, explicit owner approval, secrets management, audit logging, redaction, rate limits, and read-only defaults. It should not reuse fixtures as evidence of live behavior.

