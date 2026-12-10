# Detection architecture: what's covered, and the blind spots (LAB, 2026-11-06)

Map: `detection-map.yaml` (12 behaviours: risk → telemetry requirement → detection → response). Validated end to end by `validate.py` under SIM-2026-014.

| Run | State | Result |
|---|---|---|
| 1 | lab as found after a restart: every service down | 0 validated · 2 BLIND · 6 TEST FAILED. And nothing paged that the sources were dead → **DET-000 added** |
| 2 | lab started normally | 6 validated · B1 SILENT · B2, B8 BLIND |
| 3 | after DET-008 v2, CHG-0112 and CHG-0113 | **9 of 9 testable validated**, paged 25–30 s after each test (REQ-06: 15 min) |

## What run 2 found, and the fix
- **B1 SILENT:** DET-008 had `vetadmin` hard-coded, so a supplier admin login from an unknown address never paged. This is why it stayed silent on SIM-2026-013 (the Stage 8 project question). v2 reads the `role-admins` group.
- **B2 BLIND:** the audit watch on admins' authorized_keys had only ever been added by test scripts, so every restart lost it. CHG-0112 puts it in the lab start script, for every member of `role-admins`. Proven by a stop and start (`out/CHG-0112-after-restart.txt`).
- **B8 BLIND:** Postgres log lines had no user name, so a denied assistant query couldn't be attributed. CHG-0113 sets `log_line_prefix` to `… user=%u db=%d`.

## Still weak in what's validated
- DET-010 paged **three times for one test** (append, restore copy, chown): it needs grouping by time and file.
- `auid=unset` in DET-010's records: the test ran outside a login session, so "who" is missing here. The telemetry requirement asks for it. Test again from a real SSH session before calling B2 done.
- DET-000 pages once per source and state. A second outage of the same source wouldn't page again until the pipeline restarts.
- "Paged" means a line in `out/pager.log`, a stand-in. Reaching a person's phone is still untested (as in P9-V3, C11).

## Blind spots (from `coverage.py`)
| Risk | Why it's blind | What's needed |
|---|---|---|
| K1 server loss / encryption (B10) | no heartbeat, no file-change-rate telemetry | heartbeat on srv and share; change-rate detection; page R-BACKUP |
| K12 forged webhook (B9) | the C10 prototype rejects but logs nothing | log every rejection with reason and source |
| K8 drug register (B11) | the 2027 system isn't chosen | audit trail as a selection requirement (C18) |
| K2 lost notes, K4 booking outage, K5 card data, K7 dosage advice, K9 SMS, K10 Eastgate | **unmapped: no behaviour written down at all** | e.g. backup job failure alerts (K2), C19 card scan results (K5), C08 test results (K7), C14 daily verify (K10) as detections |

COVERED means every behaviour mapped to the risk was validated. It's only as good as the behaviour list.
K3 "covered" still has no behaviour for credential-file reads or cron persistence, both of which happened in INC-0043 and SIM-2026-013.
