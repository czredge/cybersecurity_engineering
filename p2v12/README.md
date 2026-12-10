# P2-V12 · Verifying AI Outputs

Stage 2 · Automation and AI · Lesson 24 of 98

*AI answers sound right even when they're wrong. Catch an inaccurate explanation and correct it with evidence.*

**Book and video:** chapter P2-V12 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Identify and correct an inaccurate AI explanation.

## Before you start

Your lab VM. Take a snapshot first. Time: about 45 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `verification-checklist.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Ask an AI assistant to explain something in your lab, such as why a command behaves differently under cron or `sudo`.
2. Split the answer into separate, checkable claims, and list them in the kit's `verification-checklist.md`.
3. Check each claim against a primary source or a safe test. The video's checks, for example:

```
strings /usr/sbin/cron | grep '^/usr/bin:'                     # cron's default PATH
env -i PATH=/usr/bin:/bin /bin/sh -c 'command -v ip; echo "exit=$?"'
```

4. Mark each claim **confirmed**, **false**, or **unverified**, with its evidence.
5. Write the corrected explanation. If every claim checks out, ask another question until one doesn't.

## You're done when

- [ ] Every claim is marked, with evidence.
- [ ] You've written a corrected explanation for at least one false claim.

## If it doesn't work

- **Every claim is true.** Ask about something more specific to your system: a version, a default value, or a file path.
- **You can't test a claim safely.** Mark it unverified, and say what test would settle it.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
