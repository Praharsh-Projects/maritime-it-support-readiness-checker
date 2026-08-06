# Field references

The fixture fields are simplified and manually authored. They do not claim to be complete API or PowerShell exports.

## Microsoft 365-style identity fields

- `user_principal_name`, `account_enabled`, `usage_location`, `assigned_licenses`, and `license_assignment_states` are informed by the [Microsoft Graph user resource](https://learn.microsoft.com/en-us/graph/api/resources/user?view=graph-rest-1.0).
- The preview-only licence delta reflects the shape and privilege sensitivity described by Microsoft's [assignLicense API](https://learn.microsoft.com/en-us/graph/api/user-assignlicense?view=graph-rest-1.0). The checker never authenticates or sends this request.
- `mfa_registered` and `mfa_required` are exercise-specific booleans, not a claim of a complete Conditional Access assessment.

## Windows endpoint fields

- Defender status concepts are informed by [Get-MpComputerStatus](https://learn.microsoft.com/en-us/powershell/module/defender/get-mpcomputerstatus?view=windowsserver2025-ps).
- Volume protection concepts are informed by [Get-BitLockerVolume](https://learn.microsoft.com/en-us/powershell/module/bitlocker/get-bitlockervolume?view=windowsserver2025-ps).
- Patch age, reboot state, free disk, and OS build are supplied fixture values. The checker contains no Windows collector or PowerShell invocation.

## Local learning thresholds

The 30-day patch/config-backup, 48-hour signature, 15-percent free-space, 180-day restore-test, and 365-day firmware-review thresholds are deliberately visible exercise defaults. They are not vendor recommendations or a substitute for an organisation's risk-based policies.

