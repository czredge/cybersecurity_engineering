# P7-V1 · Attacker Behavior

Stage 7 · Detection Engineering · Lesson 72 of 98

*To catch attackers, think like one. Describe real attacker behavior and the evidence it leaves behind.*

**Book and video:** chapter P7-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Describe one attacker behavior and the evidence it really leaves, from a lab test.

## Before you start

A disposable lab VM with auditd. Time: about 75 minutes, including the video.

## Files

In this folder:

- `attack_lookup.py`
- `behavior-worksheet.md`
- `behavior.md`
- `evidence.py`
- `out/` (9 files)
- `run.sh`

## Steps

The options below are the ones used in the video.

1. Pick a technique that matters in your environment. Look it up in ATT&CK, and note the version (the video uses v20). The kit's `attack_lookup.py` reads the technique's tactics, platforms, and detection analytic.
2. Set up evidence collection first. The video's auditd rules watch the cron locations for writes and the `crontab` tool for execution.
3. Run at least three procedures with a harmless payload: `bash run.sh`. It takes hashes before and after, and removes every change.
4. Collect the evidence per procedure: `python3 evidence.py`. Query each audit key separately.
5. Mark each piece of evidence invariant or incidental, and write down the gaps.
6. Fill in `behavior.md` (the worksheet is `behavior-worksheet.md`): tactic, technique, procedures, evidence, invariant, and gaps.

## About this kit

Runs one technique, T1053.003 Scheduled Task/Job: Cron, four ways, with a harmless payload (`/bin/true`, marked `P7-V1-LAB`) and removes every change. Run as root in a disposable VM or container with auditd. Lab accounts `alice` and `bob` must exist.

| Step | Command | Output |
|---|---|---|
| run the four procedures + cleanup | `bash run.sh` | `out/steps.txt`, `out/hashes-*.txt` (after-cleanup = before) |
| query each audit key separately | `ausearch -i -k cron_file --start T0`, `-k crontab_exec` | `out/audit-cron_file.txt`, `out/audit-crontab_exec.txt` |
| evidence per procedure | `python3 evidence.py` | `out/evidence.txt` |
| look up the technique in ATT&CK | `python3 attack_lookup.py T1053.003` (needs `data/enterprise-attack.json` from MITRE's attack-stix-data) | `out/attack-T1053.003.txt` |

`out/audit-query-v1.txt` is my first query: `ausearch` given two `-k` keys returned only the crontab executions. Write-up: `behavior.md`.
ATT&CK® is a registered trademark of The MITRE Corporation; the data is MITRE's, used under its terms of use.

## You're done when

- [ ] At least three procedures, each with the evidence it left.
- [ ] Invariant and incidental evidence are separated.
- [ ] The gaps are written down, and every change is removed (hashes match).

## If it doesn't work

- **A query finds fewer events than expected.** `ausearch` used only one of two keys. Query each key separately.
- **The user ID field is unset.** Containers have no login sessions. Note it as a gap; on a real host the audit user ID survives sudo.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
