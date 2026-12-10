# P3-V9 · MITRE ATT&CK Fundamentals

Stage 3 · Security Foundations · Lesson 40 of 98

*MITRE ATT&CK is the shared language of defenders. Learn tactics, techniques and procedures by mapping a real scenario.*

**Book and video:** chapter P3-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Map a simple attack scenario to ATT&CK tactics and techniques, and check the mapping.

## Before you start

Your lab VM, and the ATT&CK data file (the kit's README shows how to download it). Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `attack_map.py`
- `mapping.csv`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Download the Enterprise ATT&CK STIX data as the README describes. It's about 55 MB, so it isn't in the kit.
2. Choose a scenario: the video's ransomware attack, the stolen contractor password, or the booking app flaw from P3-V6.
3. Write five to eight steps as procedures: what exactly happened.
4. Map each step to a technique and tactic, and label the evidence: **observed**, **assumed**, or **unknown**.
5. Check it: `python3 attack_map.py mapping.csv`. Fix what it flags, such as revoked IDs or a technique under the wrong tactic.
6. Record the ATT&CK version, and write one sentence: which step would you most want to detect, and why?

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every step has a technique, a tactic, and an evidence label.
- [ ] The checker reports no problems, and the version is recorded.

## If it doesn't work

- **A technique ID is reported as revoked.** Look up its replacement in the data, and update the mapping.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
