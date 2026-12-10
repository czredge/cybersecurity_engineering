# Storage, retention and restore (P5-V7)

| Stream | Retention | Why |
|---|---|---|
| logs_auth | 365 days | UC1, UC2, UC6, UC7 (collection plan) |
| logs_dns | 90 days | UC4 |
| logs_web | 30 days | lab decision; investigations use the portal's events |

- Policy: `pipeline/lifecycle.json`. A day is deleted only when it's entirely older than the retention; plan first, then apply (`evidence/retention-apply.txt`: 116 partitions dropped, 21.3 MB freed).
- Legal holds: INC-0042 (incident days) and INC-0031 (inside the web deletion window, so the hold rule was actually exercised: 2 partitions kept).
- Snapshot retention: the same policy and holds applied to snapshots (`evidence/snapshot-lifecycle.txt`: 232 objects expired, 4 kept for a hold); otherwise deleted data lives on in backups.
- Restore: one partition through a scratch database, verified against its manifest (239/239 rows, content hash matches), then production (`evidence/restore-one.txt`). Full test: 247/247 partitions verified, 140,571 rows, 18 s (`evidence/restore-all.txt`).

Last tested: 2026-11-03
