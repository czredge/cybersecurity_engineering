# P4-V9 · Stage 4 Project

Stage 4 · Infrastructure Security · Lesson 54 of 98

*Your Stage 4 portfolio project: secure an application environment and back every claim with evidence.*

**Book and video:** chapter P4-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Secure a small application environment, with evidence, exceptions, recovery, and residual risk.

## Before you start

Your Stage 3 project, and the labs from P4-V1 to P4-V8. Time: about 15 to 20 hours.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `stage4-project-brief.md`
- `check_package.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Read `stage4-project-brief.md`. Use your Stage 3 environment and risk register, not ExampleVet. Fictional data only, and no real credentials, even in evidence files.
2. Build the nine parts:

| Part | What it contains |
| --- | --- |
| Scope | The environment and the benchmarks you used |
| Risks | Scored before and after |
| Controls | Area, risks, ATT&CK techniques, benchmark reference, operational impact |
| Exceptions | Compensating control, owner, a different approver, expiry within 12 months |
| Validation | Expected, observed, result, date, and evidence file; a negative test for every control |
| Remediation records | From P4-V8, citing evidence inside the package |
| Recovery | RTO, RPO, numbered steps, one timed restore |
| Residual risk | Every risk before and after, and the monitoring need it leaves |
| Decision log | Your key decisions, one page |

3. Check it: `python3 check_package.py <your-folder>`. Try `draft-with-mistakes/` too.
4. Hand in the folder, the checker output, and the decision log.

**Rubric:** the same six questions as every stage, each scored 0, 1, or 2.

## You're done when

- [ ] The checker passes.
- [ ] Every control has a negative test with saved evidence.
- [ ] Every exception has an owner, a different approver, and an expiry.

## If it doesn't work

- **The checker says a control lacks a negative test.** Add a test that must be refused or caught, such as an admin login without MFA.
- **An exception has no expiry.** "Permanent" isn't an expiry. Set a date within 12 months.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
