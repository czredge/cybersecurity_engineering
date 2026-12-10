# INC-0043 incident timeline (UTC)

Generated from `case/INC-0043.yaml` by `render_timeline.py`; edit the record, not this file.

| Time (UTC) | Kind | Event | Evidence |
|---|---|---|---|
| 2026-11-04T20:59:59Z | attacker | SSH login vetadmin from 127.0.0.77 with the admin key (upper bound) | E07, E01 |
| 2026-11-04T20:59:59Z | attacker | discovery: id, hostname, ls | E01 |
| 2026-11-04T21:00:01Z | attacker | read ~vetadmin/.aws/credentials (key AKIDLABEXAMPLE0001) | E01, E02 |
| 2026-11-04T21:00:03Z | attacker | crontab line for vetadmin: */30 /bin/true # beacon | E01, E03 |
| 2026-11-04T21:00:07Z | attacker | 3 DNS queries to exfil.example; labels decode to clients-2026-10.csv | E01, E06 |
| 2026-11-04T21:00:10Z | attacker | stolen key downloads exports/clients-2026-10.csv | E05 |
| 2026-11-04T21:00:13Z | attacker | stolen key stops examplevet-audit trail | E05 |
| 2026-11-04T21:00:15Z | response | exported audit records and copied logs (collection) | — |
| 2026-11-04T21:01:07Z | response | investigate.py v1 read ~vetadmin/.aws/credentials to get the key ID | — |
| 2026-11-04T21:01:33Z | response | investigate.py v2, same read | — |
| 2026-11-05T00:40:00Z | response | alert: DET-001 (cron change) on vetsrv01, vetadmin crontab write at | — |
| 2026-11-05T00:41:26Z | response | registered evidence E01–E07 (sha256, read-only copies) | — |
| 2026-11-05T00:52:51Z | response | containment (contain.sh): pre-state saved and hashed in out/pre/; test SSH logins from 127.0.0.77/.78/.10; DNS test queries | — |
| 2026-11-05T01:09:40Z | response | opened CHG-0108; started lab services; re-applied C1 | — |
| 2026-11-05T01:09:47Z | response | cron watches added, crontab -r -u vetadmin (CHG-0108) | — |
| 2026-11-05T01:09:48Z | response | credentials file moved to quarantine; IAM user backup-svc + new key | — |
| 2026-11-05T01:09:52Z | response | verification logins (old key .77/.78, new key .10) and DNS queries | — |

Milestones: first malicious 2026-11-04T20:59:59Z · detected 2026-11-05T00:40:00Z · acknowledged 2026-11-05T00:41:00Z · contained 2026-11-05T00:53:08Z · recovered 2026-11-05T01:09:53Z
