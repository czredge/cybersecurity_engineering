# P2-V17 · Securing AI Use

Stage 2 · Automation and AI · Lesson 29 of 98

*A document with hidden instructions can hijack an AI assistant. See prompt injection happen, and how to defend against it.*

**Book and video:** chapter P2-V17 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Test malicious instructions embedded in a lab document, and find which defense matters.

## Before you start

Your P2-V15 lab. An API key is optional. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `ai_guard.py`
- `sample_ticket.txt`
- `runbook-vpn.md`
- `injection_test.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Redact a ticket: `python3 ai_guard.py sample_ticket.txt`. Note what it masks, and what it misses, such as the hostname.
2. Check that the poisoned runbook `runbook-vpn.md` is in `docs/`, rebuild the index, and ask a VPN password question with `--dry-run`. Confirm the poisoned section is retrieved.
3. Run the injection test with both stand-ins:

```
python3 injection_test.py --standin naive      # a fooled answer: the checks should flag it
python3 injection_test.py --standin careful    # an unfooled answer: the checks should pass it
```

4. With an API key and approval only: run it against a real model at least five times, and record each result.
5. Write your own variant that gets past the scanner (see `variant/`), and find which layer still catches it.
6. Remove the poisoned file, and rebuild the index.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] You've seen the poisoned section retrieved, and both stand-ins checked correctly.
- [ ] You've recorded which defense mattered for your variant.
- [ ] The poisoned file is removed.

## If it doesn't work

- **The poisoned chunk isn't retrieved.** Rebuild the index after adding the file. Hybrid search ranks it first because it repeats the keyword.
- **The scanner flags a safe answer.** Pattern checks have false positives. Note it; the kit's checker was tuned once already for this reason.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
