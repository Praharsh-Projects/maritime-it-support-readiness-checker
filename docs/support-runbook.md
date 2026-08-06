# Support runbook for the synthetic exercise

## 1. Confirm scope and impact

- Record ticket ID, reporter, affected user/device/service, start time, location, and business impact.
- Check whether the issue affects one user, one site, a vessel, or a shared service.
- Preserve the original observation. Do not treat a generated finding as proof of root cause.

## 2. Validate identity and inventory

- Match hostname, asset tag, location, owner, platform, address, VLAN, and lifecycle state.
- For account work, verify the requester and approved owner through the organisation's process.
- Stop and escalate if an asset or user cannot be confidently identified.

## 3. Use a low-risk troubleshooting order

1. Reproduce and capture the exact symptom.
2. Check physical power/link indicators when authorised and on site.
3. Review local status, logs, queue, free space, time, and network configuration.
4. Compare address/prefix/gateway/DNS and approved VLAN information.
5. Check service dependencies and recent approved changes.
6. Try only reversible, authorised actions; record result and timestamp.

For printers, preserve failed-job details before clearing a queue. For Windows security settings, backups, network appliances, and identity changes, collect evidence and escalate before making an unapproved change.

## 4. Prioritise and escalate

- **Critical:** disabled protection, stale leaver access, stopped critical service, missed RPO, or duplicate address affecting service.
- **High:** stale security signatures, unprotected laptop, licence errors, stale configuration backup, or restore evidence outside policy.
- **Medium/low:** degraded peripheral or hygiene issue without confirmed business outage.

An escalation should include impact, timeline, evidence, safe checks attempted, results, suspected dependency, requested owner, and next decision. Do not include secrets or unnecessary personal data.

## 5. Validate and close

- Re-read the state after an authorised fix.
- Confirm service with the affected user or service owner.
- Update inventory and knowledge documentation.
- Link evidence to the ticket and record residual risk or follow-up work.

This runbook is a learning aid. It does not replace company policy, vessel safety procedures, change control, or security requirements.

