# P9-V6 · Design Review and Communication

Stage 9 · Security Architecture · Lesson 97 of 98

*A great design still has to win approval. Defend a security proposal and record the decisions.*

**Book and video:** chapter P9-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Defend a proposal, and document the decisions.

## Before you start

Your Stage 9 files from P9-V1 to P9-V5. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `decisions.yaml`
- `challenges.yaml`
- `decision_check.py`
- `REPORT-owner.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Write `decisions.yaml`: each decision with real options, their costs and consequences, a recommendation, a decider with the authority, evidence as a file and the text it must contain, and a review point.
2. Write the exceptions, each approved by someone with the authority, with compensating controls that exist and an expiry within six months.
3. Write `challenges.yaml`: the questions each stakeholder would really ask, with answers, or marked open with an owner and a date.
4. Write the one-page report, with a source tag on every figure.
5. Check everything: `python3 decision_check.py`.
6. Read the report as the owner would, and fix what the checker can't catch. Produce `REPORT-owner.md` with footnotes.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every decision has a decider with authority, and evidence the checker finds.
- [ ] Every exception expires and names compensating controls.
- [ ] Every figure in the report matches its source, and you've read it as the owner.

## If it doesn't work

- **An exception fails the checker.** Check who approved it. Only the owner may accept High risks.
- **A figure isn't found in its source.** Check formatting, such as dollar signs and trailing commas.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
