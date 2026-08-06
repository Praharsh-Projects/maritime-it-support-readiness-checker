# Architecture

```text
Synthetic JSON snapshots
  |-- office/vessel assets
  |-- Microsoft 365-style users
  `-- account-change request
            |
            v
Strict Pydantic contracts (extra fields rejected)
            |
      +-----+---------------------+
      |                           |
      v                           v
Deterministic checks       Guarded plan builder
      |                    execution_authorized=false
      v                           |
Assessment report                v
      |                    Preview-only JSON
      +--> JSON / Markdown / CSV / escalation pack
```

## Design choices

1. **Offline by construction.** No HTTP, WinRM, PowerShell, Graph, SSH, printer, or device client exists in the runtime package.
2. **Strict evidence.** Pydantic models reject unknown fields and validate addresses, prefixes, ranges, enumerations, timestamps, and cross-field constraints.
3. **Deterministic checks.** The same snapshot always produces the same ordered findings and summary.
4. **Visible thresholds.** Learning thresholds live beside each check and are described as exercises, not universal policy.
5. **Fail closed.** A recorded approval changes plan metadata but never changes `execution_authorized` from false and never creates a live command.
6. **Multiple audiences.** JSON supports automation; Markdown supports review; CSV supports inventory work; the escalation pack preserves evidence and next steps.

## Trust boundaries

Input JSON is untrusted evidence. Schema validation happens before assessment. The generated plan is advisory text only and is not executable. A real organisation would need authenticated collection, authorisation, change control, audit logging, secrets management, policy ownership, and human verification.

