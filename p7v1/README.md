# P7-V1 · Attacker Behavior

Stage 7 · Detection Engineering · Lesson 72 of 98

*To catch attackers, think like one. Describe real attacker behavior and the evidence it leaves behind.*

**Book and video:** chapter P7-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Describe one attacker behavior and the evidence it really leaves, from a lab test.

## Before you start

A disposable lab VM with auditd. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `attack_lookup.py`
- `run.sh`
- `evidence.py`
- `behavior.md`
- `behavior-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Pick a technique that matters in your environment. Look it up in ATT&CK, and note the version (the video uses v20). The kit's `attack_lookup.py` reads the technique's tactics, platforms, and detection analytic.
2. Set up evidence collection first. The video's auditd rules watch the cron locations for writes and the `crontab` tool for execution.
3. Run at least three procedures with a harmless payload: `bash run.sh`. It takes hashes before and after, and removes every change.
4. Collect the evidence per procedure: `python3 evidence.py`. Query each audit key separately.
5. Mark each piece of evidence invariant or incidental, and write down the gaps.
6. Fill in `behavior.md` (the worksheet is `behavior-worksheet.md`): tactic, technique, procedures, evidence, invariant, and gaps.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] At least three procedures, each with the evidence it left.
- [ ] Invariant and incidental evidence are separated.
- [ ] The gaps are written down, and every change is removed (hashes match).

## If it doesn't work

- **A query finds fewer events than expected.** `ausearch` used only one of two keys. Query each key separately.
- **The user ID field is unset.** Containers have no login sessions. Note it as a gap; on a real host the audit user ID survives sudo.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
