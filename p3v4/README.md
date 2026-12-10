# P3-V4 · Security Principles

Stage 3 · Security Foundations · Lesson 35 of 98

*Too many permissions is the silent problem in most networks. Find excessive privileges and fix them with least privilege.*

**Book and video:** chapter P3-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Identify excessive privileges and correct them, without stopping legitimate work.

## Before you start

Your lab VM. Take a snapshot first. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `access-policy.csv`
- `priv_audit.py`
- `fix-privileges.sh`
- `fix-pagers.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Write an access policy for four or five roles in `access-policy.csv`: what each role should be able to do.
2. Create the accounts, and give three of them more access than they need, such as `sudo` rights, the `docker` group, or a pager command under `sudo`.
3. Audit: `sudo python3 priv_audit.py`. Confirm it finds what you planted, and nothing you didn't expect.
4. Write the correction as a script, review it, and run it. The kit's `fix-privileges.sh` and `fix-pagers.sh` are the video's two passes.
5. Audit again until it's clean.
6. For each change, write one line: what you removed, and what the person can still do.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] The audit is clean.
- [ ] Every change has a one-line explanation, including what still works.

## If it doesn't work

- **The audit reports accounts you didn't create.** Your VM's default accounts, such as `ubuntu`, belong in the policy file too.
- **Someone can't do their job after the fix.** A correction that stops the work will be undone. Grant the specific command they need, not a broad right.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
