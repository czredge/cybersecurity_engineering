# Behaviour description: cron persistence (ExampleVet lab, 2026-11-04)

**Tactic (why):** Persistence, also Execution and Privilege Escalation: come back after a reboot or logout, run code on a schedule, possibly as root.
**Technique (what):** T1053.003 Scheduled Task/Job: Cron (ATT&CK Enterprise v20). Platforms: Linux, macOS, ESXi. Used by 19 groups, campaigns and malware families in v20.
**Procedures (how, exactly):** four, run in the lab with a harmless payload and removed afterwards (`run.sh`):

| | Procedure | Process that wrote | Account |
|---|---|---|---|
| P1 | user's crontab via `crontab -` | crontab (setgid crontab) | alice |
| P2 | file dropped in `/etc/cron.d/` by a shell redirect | sh (dash) | root |
| P3 | line appended to `/etc/crontab` from Python | python3 | root |
| P4 | another user's spool file written directly, owner set to bob | python3 | root |

**Observable evidence (real, `out/evidence.txt`):**
- A write, rename, chmod or chown on a cron location (`/etc/crontab`, `/etc/cron.d/`, `/var/spool/cron/`): **4 of 4** procedures (auditd watch, ATT&CK data component *File Modification*).
- Execution of the `crontab` tool: **1 of 4** (auditd execve, *Process Creation*). Incidental to one procedure, not to the technique.
- Cron-location content hash changed: **4 of 4**, but no actor and no exact time.
- The new line's content: `* * * * * … /bin/true` (a schedule and a command); the command is what an analyst investigates next.

**Invariant vs incidental:** the change to a cron location is required by every procedure; the tool, the shell, the language and the file owner are choices. P4's file is owned by bob, but root wrote it: the file's owner isn't the actor.

**Gaps found:**
- `auid` was unset in every event: the container has no login sessions, so the change can't be tied to the person who logged in. On a real host, auid survives `sudo`.
- The cron daemon wasn't running: the jobs were installed but never ran, so there is no execution evidence (the second half of the behaviour) in this lab.
- My first evidence query passed two `-k` keys to `ausearch` and returned only the crontab executions (`out/audit-query-v1.txt`); querying each key separately found all 18 file events.
