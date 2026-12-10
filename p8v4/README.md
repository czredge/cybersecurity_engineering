# P8-V4 · Containment

Stage 8 · Operations and Response · Lesson 86 of 98

*Pull the plug and you might break the business. Choose proportionate containment, and test it.*

**Book and video:** chapter P8-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Choose and test proportionate containment, with tested rollbacks.

## Before you start

Your INC-0043 record and the lab VM from P8-V2. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `contain.sh`
- `metrics.md`
- `case_check.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Re-verify the evidence register, then save and hash the state you're about to change.
2. Write the tests as requirements: the attacker's key must be refused from any address, the admin must still get in, the exfiltration domain must not resolve, the booking system must, and cloud logging must be on. Run them first as a baseline.
3. Test each option with `contain.sh`: isolate the server, block the address, replace the key, sinkhole the domain, and restart cloud logging.
4. Record what each option stops and what it breaks, and reject the ones that fail a requirement.
5. Write and test a rollback for every applied control.
6. Record what you couldn't test, update the record, and define your timing metrics in `metrics.md`. Check it with `case_check.py`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Evidence was re-verified before and after.
- [ ] Every option was tested against the requirements, with a reason to keep or reject it.
- [ ] Every applied control has a tested rollback, and untestable steps are marked partial.

## If it doesn't work

- **The stolen key still works.** An address block doesn't contain a stolen credential. Replace the key.
- **A cloud key can't be tested.** The emulator doesn't check keys. Mark it partial, not done.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
