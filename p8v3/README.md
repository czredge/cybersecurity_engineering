# P8-V3 · Case Management

Stage 8 · Operations and Response · Lesson 85 of 98

*If it isn't written down, the next shift can't continue it. Build an incident record that survives a handover.*

**Book and video:** chapter P8-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Write a complete incident record that survives a handover.

## Before you start

Your P8-V2 timeline and evidence. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `evidence.py`
- `INC-0043.yaml`
- `case_check.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Open the case from the alert, with the time you became aware and the severity with its reason.
2. Register the evidence: `python3 evidence.py`. Keep read-only copies, and log what your own investigation touched.
3. Write the timeline and findings in `INC-0043.yaml`, citing evidence IDs, with confidence for each finding and a list of unknowns.
4. Name an incident lead and owners, and give every action an owner, a due time in UTC, and a status.
5. Escalate every trigger the record states, with a time and a decision.
6. Write the handover: the state in one line, the next three actions, open questions, and current risks.
7. Check the record: `python3 case_check.py`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every evidence file is registered, and its hash still matches.
- [ ] Every finding cites evidence and has a confidence level.
- [ ] Every trigger has an escalation, every action has an owner, and the checker passes.

## If it doesn't work

- **Times become datetime objects.** Quote times in YAML.
- **A list item turns into a key and a value.** Quote any list item that contains a colon.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
