# INC-0043 investigation (simulated compromise SIM-2026-012, 2026-11-04)

Investigated as if real, from `collected/` only. The hidden answer key was compared afterwards (`score.py`). All times are UTC; the local time zone is −05:00.

## Timeline (from `out/investigate-run.txt`)
| UTC | Phase | What | Evidence |
|---|---|---|---|
| 20:59:55 | (before) | another key, AKIDLABSETUP0002, created the buckets and the trail | cloud_recording.jsonl:1–5 |
| ≤ 20:59:59.059 | identity | SSH login **vetadmin** from **127.0.0.77**, admin key SHA256:fHlRg… | sshd.log:6 (no timestamp) + first child process in audit |
| 20:59:59 | endpoint | `id`, `hostname`, `ls -a /home/vetadmin`: discovery | audit admin_exec |
| 21:00:01.071 | endpoint | `cat ~/.aws/credentials`: key **AKIDLABEXAMPLE0001** | audit admin_exec + cred_read |
| 21:00:03.075 | endpoint | `crontab -` → crontabs/vetadmin: **persistence** (`*/30 … # beacon`) | audit admin_exec + cron_file |
| ≤ 21:00:06.991 | identity | second SSH session, same user, source and key | sshd.log:15 + audit |
| 21:00:07 | network | 3 DNS queries to exfil.example; the hex labels decode to **"clients" "-2026-" "10.csv"** | dns.log:5,7,9 ↔ `dig` in audit (same second) |
| 21:00:10 | cloud | stolen key: list buckets, list `examplevet-backups`, **download exports/clients-2026-10.csv** | cloud_recording.jsonl:6–8 |
| 21:00:13 | cloud | stolen key: **StopLogging** on examplevet-audit | cloud_recording.jsonl:9 |

## Pivots that joined the sources
1. **SSH session → commands:** sshd's "User child is on pid 252" = the parent PID of the session's commands in audit. That pivot also gives the login a time, because sshd's own log has none.
2. **Command → file:** the `cat` and the credential-file audit watch give the same second.
3. **Credentials file → cloud:** the key ID in `~vetadmin/.aws/credentials` is the key that signs the cloud calls 9 s later.
4. **Command → DNS:** each `dig` argument equals a query name in the resolver log. The resolver only sees 127.0.0.1.
5. **DNS ↔ cloud:** the decoded DNS labels spell the name of the file downloaded from the bucket.

## Findings
- **Account:** vetadmin, via the admin SSH key, from 127.0.0.77. How the attacker got that key isn't in the evidence.
- **Credential theft:** the cloud key stored in vetadmin's home directory (a lab fake).
- **Persistence:** a user crontab line for vetadmin, still present. The cron daemon isn't running in the lab.
- **Data:** `clients-2026-10.csv` was downloaded from the backup bucket. Its name was also sent out in DNS labels. The DNS queries carried only the file name, not its contents.
- **Defence evasion:** the cloud audit trail was stopped at 21:00:13. **After that the cloud is a blind period**, and later cloud actions are unknown.

## Precision and gaps
- SSH login times are **upper bounds** (first command). DNS and cloud times have whole-second precision; audit has milliseconds.
- `score.py` vs the answer key: v1 got **6/7** steps. `id`/`hostname` were missed (a trailing space in the parsed arguments), and the crontab spool write was missed (a relative path in the audit record). v2 got **7/7**. Matches were within −0.7…+0.3 s. The answer key's times are when the simulation script logged each step, so they lag the action slightly.
- Not visible: what 127.0.0.77 is, what happened to the downloaded file, any cloud activity after StopLogging, and whether the beacon would have run (no cron daemon).

## Next
Case record (P8-V3) → containment (P8-V4): the vetadmin key, the cloud key and the crontab line.
