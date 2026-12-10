# P3-V8 · Professional Practice

Stage 3 · Security Foundations · Lesson 39 of 98

*Testing security without permission can end a career. Set the rules of engagement before any security exercise.*

**Book and video:** chapter P3-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Establish written rules for a lab security exercise, and test inside them.

## Before you start

Your lab VM, with the P3-V6 app if you want a test target. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `rules-of-engagement.md`
- `scope.conf`
- `scope_guard.py`
- `evidence.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Copy the kit's `rules-of-engagement.md` and fill in every section for your lab: owner, scope, window, methods, stop conditions, contacts, evidence, privacy, and reporting.
2. Sign it, even if you're both the owner and the tester. Writing it down is the point.
3. Put the scope in `scope.conf`.
4. Run one allowed test and one refused test through the guard, for example `python3 scope_guard.py curl -I http://127.0.0.1:8080/` and the same against an address outside scope.
5. Collect one piece of evidence, then verify it: `python3 evidence.py collect <file>`, then `python3 evidence.py verify`.
6. Write one finding the way the template shows.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Your rules of engagement are complete and signed.
- [ ] The guard allowed one test and refused another.
- [ ] One piece of evidence is collected, hashed, and verified.

## If it doesn't work

- **The guard allows something it shouldn't.** Check `scope.conf`. And remember it's a guardrail: add firewall rules for real enforcement.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
