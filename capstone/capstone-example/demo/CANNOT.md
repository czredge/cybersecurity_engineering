# What the design still cannot detect or prevent (from SIM-2026-015, run 2, 2026-11-06)

Each line comes from `report-run2.txt` (observed) or from a known gap with its source.

## Not detected (observed in the demo)
| Step | Behaviour | Why | Fix needed |
|---|---|---|---|
| S2 | credential file read (`/etc/examplevet/backup.env`) | no telemetry: the `cred_read` watch exists only in test scripts, not the start script | add the watch to the start script; a rule for reads by non-service accounts |
| S4 | crontab persistence | no telemetry at start (no `cron_file` watch), and P7's DET-001 isn't in the live pipeline | add both |
| S5 | 6 files read on the clinical share | telemetry **is** collected (`share_read`), but **no rule** reads it | a rule for admin-account reads of clinical data; needs a baseline of normal use |

## Not prevented (observed)
| Step | Behaviour | Why |
|---|---|---|
| S1 | supplier key-only login from an unknown address | the second factor (C01) was only prototyped on a test sshd; the live sshd has `UsePAM no` |
| S10 | backup version deleted | object lock (C03) was only tested in the emulator on another bucket; the live bucket is versioned, not locked |
| S7 | client export downloaded with a test key | nothing limits who can read exports: detection only |

## Detected, but weak
- One attacker session produced **5 DET-008 pages** (one per SSH connection). It needs grouping by source and account.
- DET-009's page text includes labels from **earlier test runs** (it groups all history by domain).
- During a 100-second pipeline outage, S9, S10 and S12 paged **103–112 s** late. That's still inside REQ-06's 15 minutes, but only because the outage was short. The watchdog paged after 87 s.

## Fixed during the demo
- **Run 1:** the pipeline's restart baseline swallowed S9, S10 and S12 for good, and nothing noticed the pipeline had stopped (S11).
- **Run 2:** pipeline v3 keeps state across restarts, and a watchdog outside it pages on a stale heartbeat (DET-019). All three events were paged, and so was the outage itself.

## Can't detect by design (not tested here)
- A vet or receptionist with a valid login reading records they shouldn't. That's normal use to every rule in the map.
- Misuse of the assistant through its allowed function (the client's own data, in a harmful way).
- Anything during a telemetry outage longer than the logs' own retention.
