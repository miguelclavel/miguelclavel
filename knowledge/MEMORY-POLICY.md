# Memory, backup and recovery

This directory is public-safe navigation only. Do not commit personal chat exports, credentials, customer data, private job applications, medical information, database dumps or confidential employer work. Keep operational memory in access-controlled repositories or encrypted storage.

## Project memory record

Date | project | decision | rationale | evidence/commit | validation | open issues | next action | owner.

## Backup checklist

- Preserve source history and unmerged work; record commit SHAs and production versions.
- Inventory external dependencies, database schemas, assets and secret names (never values).
- Store encrypted database and asset exports separately with retention and access controls.
- Verify checksums and test restoration in a nonproduction environment.
- Record the recovery date and any gaps. A Git repository alone is not a complete backup of a deployed service.

## Maintenance

Update project documentation with each meaningful change. Reconcile the directory periodically. Mark stale or unverified records explicitly. Do not publish private information to make AI onboarding easier.
