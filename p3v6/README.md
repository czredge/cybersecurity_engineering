# P3-V6 · Threat Modeling

Stage 3 · Security Foundations · Lesson 37 of 98

*Find the security flaws before you build, not after. Threat-model a small web app step by step.*

**Book and video:** chapter P3-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Threat-model a small web application, test it, fix two threats, and say what's still open.

## Before you start

Your lab VM. The kit's booking app is deliberately vulnerable: run it only on localhost. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `bookingapp.py`
- `threat-model.md`
- `misuse_tests.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start the lab booking app on localhost: `python3 bookingapp.py`.
2. Draw its data flows and mark the trust boundaries, as in P3-V2.
3. Apply STRIDE to each element, and list at least eight threats in the kit's `threat-model.md`.
4. Turn four threats into misuse tests, and run them: `bash misuse_tests.sh`.
5. Fix two of them in the app, and run the tests again.
6. Write what's still open, including at least one thing the model missed. The app has several flaws the video doesn't mention.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] At least eight threats, four misuse tests, and two fixes with passing tests.
- [ ] Your model lists at least one threat it missed at first.

## If it doesn't work

- **A misuse test passes before your fix.** Check that the test really attempts the misuse, and that the app is running.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
