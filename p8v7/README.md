# P8-V7 · Incident Communication

Stage 8 · Operations and Response · Lesson 89 of 98

*Engineers want details, executives want impact. Write incident updates that work for both.*

**Book and video:** chapter P8-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Write technical and management updates from the incident record, and check them.

## Before you start

Your INC-0043 record. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `comms_check.py`
- `mgmt-update-3-v1.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Check the record first, including the handover, and fix what's stale.
2. Write the technical update: status and how it was verified, a UTC timeline citing evidence, findings with confidence, done and open actions with owners, unknowns, indicators, and the time of the next update.
3. Write the management update: what happened, what it means, what you need from the reader, and what happens next, in plain words and local time. Include one decision with an owner and a deadline.
4. Define every timing metric, and say which start point you use.
5. Run `python3 comms_check.py`, fix every overclaim, and keep both versions.
6. Read every claim against the record yourself.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every fact matches the record.
- [ ] The management update has a decision, an owner, and a deadline, and no jargon.
- [ ] No overclaims remain, and you've read every claim against its source.

## If it doesn't work

- **The update lists done actions as next.** The record's handover is stale. Fix the record, then the update.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
