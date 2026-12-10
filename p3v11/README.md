# P3-V11 · From Behavior to Evidence

Stage 3 · Security Foundations · Lesson 42 of 98

*Every attacker action leaves traces. Learn which logs show logins, processes, files and network activity.*

**Book and video:** chapter P3-V11 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Identify authentication, process, file, and network evidence for one attack.

## Before you start

A disposable lab VM; the lab runs as root. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `evidence_lab.sh`
- `show_evidence.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Run the lab: `sudo bash evidence_lab.sh up`, then `sudo bash evidence_lab.sh attack`, then `sudo bash evidence_lab.sh down`.
2. Summarize what was collected: `python3 show_evidence.py`.
3. For each of the four types, fill in the worksheet:

| Type | Source | Key fields | What it shows | What it can't show | On by default? | Volume |
| --- | --- | --- | --- | --- | --- | --- |
| Authentication | sshd log | | | | | |

4. Go back to your P3-V9 mapping. For each step, name the evidence that would turn **assumed** or **unknown** into **observed**.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] All four evidence types are described, including their limits.
- [ ] Every step in your P3-V9 mapping has an evidence source, or a stated gap.

## If it doesn't work

- **Timestamps don't line up between sources.** That's real: different sources record time at different points. Note it; the video keeps the same quirk as a teaching point.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
