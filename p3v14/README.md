# P3-V14 · Stage 3 Project

Stage 3 · Security Foundations · Lesson 45 of 98

*Your Stage 3 portfolio project: assess a small application environment for assets, risks, controls and detection priorities.*

**Book and video:** chapter P3-V14 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Assess a small application environment, and deliver a linked package with a decision log.

## Before you start

Your notes and labs from P3-V1 to P3-V13. Time: about 10 to 15 hours.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `stage3-project-brief.md`
- `check_package.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Read the kit's `stage3-project-brief.md`; it has every requirement as a checklist. Choose your own environment, not ExampleVet. Use fictional or lab data only.
2. Build the eight linked files:

| File | From | Minimum |
| --- | --- | --- |
| Assets | P3-V2 | Six categories, owners |
| Risk register | P3-V3 | Five risks, treatment and owner each |
| Threat model | P3-V6 | Four questions, STRIDE, three misuse tests, what you missed |
| ATT&CK mapping | P3-V9 | 6–12 steps, evidence labels, version |
| Preventive controls | P3-V4, P3-V7 | One per risk scoring 15+, with owner and verification |
| Telemetry requirements | P3-V11 | One row per technique, including what you won't monitor and why |
| Detection value | P3-V12, P3-V13 | Two opportunities, six questions, labeled numbers |
| Decision log | | Your five key decisions, one page |

3. Check it: `python3 check_package.py <your-folder>`. Also try the kit's `draft-with-mistakes/` to see typical failures.
4. If AI drafted any part, run the checks, and record what it got wrong and how you found out.
5. Hand in the folder, the checker output, the ATT&CK version, and the decision log.

**Rubric:** the same six questions as every stage, each scored 0, 1, or 2.

## You're done when

- [ ] The checker passes on your package.
- [ ] Your decision log explains five decisions, with alternatives.
- [ ] No secrets, real personal data, or production identifiers, including in diagrams.

## If it doesn't work

- **The checker fails a control requirement.** Every risk scoring 15 or more needs a preventive control. The worked example failed this too, at first.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
