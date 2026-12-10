# INC-0043 lessons learned (LAB EXERCISE: SIM-2026-012, handled as if real)

Blameless review, 2026-11-05. The questions are which controls and processes let this happen or slowed us down, and what we change. Who made a mistake is not the question.
Attendees (lab stand-ins): Security on-call, IT admin, Cloud owner, Privacy lead, Practice manager.

## What happened, briefly
An admin SSH key was used from an unknown address at 20:59:59Z on 4 November. The attacker read a cloud key from the admin's home directory,
downloaded one client export, sent the file name out through DNS and stopped the cloud audit trail. Detection came from a crontab change (DET-001).
Contained 13m08s after the alert; recovered and verified 29m53s after it. TTD was 3h40m01s, because detection ran over exports in the lab.

## What went well
- Containment options were tested before they were trusted: C1 alone wasn't enough (P8-V4).
- Evidence was registered and hashed before eradication changed anything.
- Triage didn't accept a test window as an explanation on its own.
- Recovery was verified with the attacker's own steps (14/14).

## Findings → tasks
See `findings.yaml` (L1–L12) and `tasks.yaml` (T-01–T-13). Every task has an owner role, a due date, a priority and an acceptance test that can fail.
`task_check.py` runs the tests: 13 tasks, 8 done, 4 open, 1 accepted risk (out/task-check-run2.txt).

| Gap | Finding | Task | Status |
|---|---|---|---|
| prevent | L1 cloud key in a home directory | T-01 weekly sweep | done |
| prevent | L5 admin key worked from anywhere | T-06 `from=` restriction (CHG-0110) | done, 3/3 |
| detect | L2 trail stopped: no alert | T-02 DET-007 | done |
| detect | L3 admin login from new source: no alert | T-03 DET-008 | done |
| detect | L4 encoded DNS labels: no alert | T-04 DET-009 (hex); T-13 base32/64 accepted risk | done / accepted |
| detect | L12 TTD 3h40m (batch detection) | T-12 live every 5 min | open |
| respond | L6 C1 lost at restart | T-05 load at start (CHG-0109) | done, 5/5 |
| respond | L7 key source unknown | T-07 old key nowhere | open (this host passes; fleet pending) |
| respond | L8 cloud key deactivation unverified | T-08 provider check | open |
| process | L9 unlogged tests | T-09 register check | done |
| process | L10 tooling read live files | T-10 read copies only | open (fails) |
| process | L11 stale handover | T-11 comms_check v2 | done |

## Detection updates, tested
DET-007/008/009 fire on the INC-0043 data (1, 2 and 1 alerts) and stay quiet on the benign set (0, 0, 0).
Retro-hunt over older lab data: 8 alerts, all known activity: INC-0043 itself, the P8-V4 containment tests and the P6-V1 simulation.
Run live after T-06, DET-008 also caught our own acceptance test from 127.0.0.78. That test was registered (P8V8-ACCEPT) with its case log.

## Root cause
How the admin key was obtained is unknown. The tasks reduce what a stolen key can do (T-06, T-01) and how long it goes unseen (T-03, T-12),
whatever the root cause turns out to be. This review doesn't claim one.
