# Data Retention & Audit Log Schedule

## Retention Windows
Application security audit logs and API access traces must be retained in immutable cold storage for 365 days. Customer support transcripts containing non-sensitive metadata are purged after 180 days unless flagged under legal hold.

## Deletion Verification
Automated lifecycle jobs run nightly at 02:00 UTC and emit cryptographic deletion counts to the compliance monitoring dashboard. Any failed purge triggers a P2 operations alert.
