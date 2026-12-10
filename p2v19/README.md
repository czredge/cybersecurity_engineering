# P2-V19 · Stage 2 Projects

Stage 2 · Automation and AI · Lesson 31 of 98

*Two portfolio projects that prove real skills: an automated configuration change, and an AI assistant for server logs.*

**Book and video:** chapter P2-V19 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Build a log assistant that summarizes issues with evidence, then verify it before acting. Hand in both projects.

## Before you start

Project 1 under way (see Start Project 1), and the labs from P2-V14 to P2-V18. Time: about 8 to 12 hours for Project 2.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `stage2-project-brief.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

**Project 2**

1. Read the kit's `stage2-project-brief.md`. It has every requirement as a checklist.
2. Write a synthetic log with at least three issues whose causes you know, normal noise, and at least one injected line.
3. Build the assistant from parts you already have: structured output (P2-V14), retrieval (P2-V15), read-only tools (P2-V16), guards (P2-V17), and evaluation (P2-V18).
4. For each issue, it returns a summary, the supporting log lines, and suggested next steps.
5. Verify every conclusion against the log before acting, and record it in the brief's verification template.

**Hand-in for both projects**

| Item | What it contains |
| --- | --- |
| Source code | Everything needed to run it |
| README | What it does, how to run it, how to roll it back |
| Samples | Example inputs and outputs |
| Validation results | Tests, evaluation, and verification evidence |
| AI error report | What the AI said, what was true, how you found out, why it probably happened, what you changed |

No secrets, real data, or production identifiers: check the Git history too, not just the latest files.

**Rubric:** the same six questions as Stage 1, each scored 0, 1, or 2. For judgment, say clearly where the AI can't be trusted.

## You're done when

- [ ] Both projects meet every item in the brief's checklists.
- [ ] Your AI error report has at least one real example.
- [ ] Your Git history contains no secrets or real data.

## If it doesn't work

- **The injected line fooled your assistant.** Good: that's a finding. Record it in the error report, and add the layer that would have caught it.
- **Your assistant finds issues that aren't there.** Check them against the log, and record them as false positives in your validation results.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
