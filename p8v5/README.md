# P8-V5 · Eradication and Recovery

Stage 8 · Operations and Response · Lesson 87 of 98

*Cleaning up an attack means proving it's gone. Remove persistence and verify the system is clean.*

**Book and video:** chapter P8-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Recover a lab system and verify its state.

## Before you start

Your P8-V4 containment and the INC-0043 record. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `sweep.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Sweep every persistence location for every local account: `python3 sweep.py`. Classify each changed file against a known fact, or flag it as unexplained.
2. Search the same files for the incident's indicators, because modification times can be reset.
3. Check that containment is still in place, and re-apply anything that was lost.
4. Under a change record, copy what you remove to quarantine with its hash, then remove it.
5. Rotate exposed credentials, and move secrets out of personal home directories.
6. Restore logging, and note what can't be verified.
7. Verify with the attacker's own steps and the business checks, run the sweep again, and re-verify the evidence register.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every changed file is explained, and the indicator search is clean.
- [ ] Removed items are quarantined with hashes, under a change record.
- [ ] Every verification passes, and what you couldn't verify is written down.

## If it doesn't work

- **A control is missing after a restart.** Re-apply it, and add an action to make it persistent.
- **Your own change alerts.** Record it as a change, and check the detection still fires without the record.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
