# Testing

The test suite covers:

- strict schemas, IP parsing, unknown fields, unique asset IDs, and change-request constraints;
- deterministic summary counts and findings across all support domains;
- gateway/VLAN and Defender failure paths;
- pending and recorded approval paths while preserving `execution_authorized=false`;
- joiner, mover, leaver, and licence-delta plan branches;
- JSON, Markdown, CSV, escalation-pack, and command-line output;
- invalid-input exit behavior.

Run the complete local gate:

```bash
ruff format --check .
ruff check .
mypy src tests
pytest --cov=maritime_it_readiness --cov-branch --cov-report=term-missing --cov-fail-under=90
```

The CI workflow also runs the public fixture through the CLI and checks that the generated plan remains unauthorised. A green workflow validates the repository implementation and fixtures only; it is not evidence of a live environment.

