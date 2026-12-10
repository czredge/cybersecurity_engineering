# P4-V1 · Identity Security

Stage 4 · Infrastructure Security · Lesson 46 of 98

*Admin accounts are the keys to the kingdom. Lock down who can be an administrator, and verify it actually worked.*

**Book and video:** chapter P4-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Restrict administrative access, and verify the results with tests.

## Before you start

A lab VM you can snapshot; the lab runs as root and changes PAM, then restores it. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `identity_lab.sh`
- `verify_access.sh`
- `access_review.py`
- `identity-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Take a snapshot. Set up the lab, then record the starting state:

```
sudo bash identity_lab.sh before
sudo bash verify_access.sh            # expect 1 of 11
sudo python3 access_review.py
```

   Save both outputs.
2. Harden: run `sudo bash identity_lab.sh harden`, or better, make the changes yourself: separate admin accounts, MFA for admins, restricted service-account keys, and `sudo` rules by role.
3. Run both checks again. Expect 11 of 11. Wait 31 seconds between runs: each one-time code can only be used once.
4. Add one test of your own to `verify_access.sh`.
5. In the kit's `identity-worksheet.md`, explain the `sudo` password trade-off you chose, and what still needs monitoring.
6. Clean up: `sudo bash identity_lab.sh down`. It restores the PAM file it changed.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Your before and after outputs are saved, and the after run passes every test.
- [ ] Your own test passes, and you've explained your `sudo` choice.

## If it doesn't work

- **The MFA test fails on a second run.** The one-time code was reused. Wait 31 seconds.
- **You're locked out of SSH.** Restore your snapshot. This is why the lab uses a second SSH server on port 2222.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
