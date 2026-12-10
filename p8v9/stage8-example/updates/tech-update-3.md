# INC-0043 technical update 3 (recovered) · 2026-11-05 20:25Z · TLP:AMBER · Security → Security, IT admin, Cloud owner

**LAB EXERCISE:** simulated compromise SIM-2026-012, handled as if real. Names, keys and data are fictional.

**Status:** recovered and verified at 01:09:53Z (14/14 checks). Severity high. Lead: Security on-call.

## What happened (UTC, 2026-11-04)
| Time | Event | Evidence |
|---|---|---|
| 20:59:59 | SSH login as vetadmin from 127.0.0.77 with the admin key | E07, E01 |
| 21:00:01 | `~vetadmin/.aws/credentials` read: cloud key AKIDLABEXAMPLE0001 | E01, E02 |
| 21:00:03 | crontab beacon added for vetadmin (`*/30 /bin/true`) | E01, E03 |
| 21:00:07 | 3 DNS queries to exfil.example, encoding the file name clients-2026-10.csv | E01, E06 |
| 21:00:10 | stolen key downloads `exports/clients-2026-10.csv` | E05 |
| 21:00:13 | stolen key stops the examplevet-audit trail | E05 |

## Findings
- F1–F3, F5, F6 high confidence (see record). F4 medium: the file **name** left via DNS; there's no evidence the **contents** did.

## Done
- Old admin SSH key removed, new key issued (A2). Address block 127.0.0.77 and exfil.example sinkhole in place (A6).
- Beacon removed under CHG-0108 (A3). Cloud key moved out of home directories, new key for backup-svc (A4). Audit trail restarted.
- Verification 14/14: the old key is refused, the attacker's steps no longer work, business checks pass.

## Open
- **A1:** the old cloud key's deactivation is **not verified** (the lab emulator doesn't check keys). Treat it as live until it's checked in real IAM.
- **A7:** the address block doesn't survive restarts (lost at 01:07:55Z; it was lost again before today's session). Due 2026-11-06 17:00Z, IT admin.
- **A8:** 30-day watch until 2026-12-05.
- **A5:** notification decision, Privacy lead, due 2026-11-06 17:00Z.

## Unknowns
How the SSH key was obtained · what 127.0.0.77 is · where the file went · cloud activity between 21:00:13Z and 00:53:05Z · other hosts trusting the key.

## Indicators (lab)
127.0.0.77 (lab stand-in address) · exfil.example · SSH key SHA256:fHlRgNTQwamzB5iTQ2GVLRRskvhylacdJMamGtflfcg · cloud key AKIDLABEXAMPLE0001

Next technical update: 2026-11-06 17:30Z, after A5 and A7, or sooner if A8 fires.
