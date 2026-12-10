# P9-V6 · Design Review and Communication

Stage 9 · Security Architecture · Lesson 97 of 98

*A great design still has to win approval. Defend a security proposal and record the decisions.*

**Book and video:** chapter P9-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Defend a proposal, and document the decisions.

## Before you start

Your Stage 9 files from P9-V1 to P9-V5. Time: about 75 minutes, including the video.

## Files

In this folder:

- `appetite.yaml`
- `challenges.yaml`
- `decision_check.py`
- `decision_check_v1.py`
- `decisions.yaml`
- `exceptions.yaml`
- `out/` (6 files)
- `render_report.py`
- `REPORT-owner.md`
- `REPORT.md`
- `WORKSHEET.md`

## Steps

The options below are the ones used in the video.

1. Write `decisions.yaml`: each decision with real options, their costs and consequences, a recommendation, a decider with the authority, evidence as a file and the text it must contain, and a review point.
2. Write the exceptions, each approved by someone with the authority, with compensating controls that exist and an expiry within six months.
3. Write `challenges.yaml`: the questions each stakeholder would really ask, with answers, or marked open with an owner and a date.
4. Write the one-page report, with a source tag on every figure.
5. Check everything: `python3 decision_check.py`.
6. Read the report as the owner would, and fix what the checker can't catch. Produce `REPORT-owner.md` with footnotes.

## About this kit

| File | What it is |
|---|---|
| `decisions.yaml` | DR-001 to DR-006: options with consequences, recommendation, decider and why, evidence (file + exact text), review point |
| `exceptions.yaml` | EX-001 to EX-003: requirement, risk, approver, proposed dates, compensating controls |
| `challenges.yaml` | Q1–Q8 from the review board, answered with evidence, or open with an owner |
| `REPORT.md` | the one-page report with `[src: file "text"]` on every figure |
| `REPORT-owner.md` | the same report for the reader, with sources as footnotes (`render_report.py`) |
| `decision_check.py` | 7 checks: decisions, authority, evidence provenance, exceptions, challenges, report figures (v2.1) |
| `decision_check_v1.py` | v1: accepted a report line if it had any source, even if the figure wasn't in it |
| `appetite.yaml` | authority rules from P9-V1 |
| `out/` | check runs 1–4 |

Evidence paths are relative to the course workspace (`/home/student/labs/cybersecurity_engineering`); the P9-V1 to P9-V5 kits hold the cited files.

## You're done when

- [ ] Every decision has a decider with authority, and evidence the checker finds.
- [ ] Every exception expires and names compensating controls.
- [ ] Every figure in the report matches its source, and you've read it as the owner.

## If it doesn't work

- **An exception fails the checker.** Check who approved it. Only the owner may accept High risks.
- **A figure isn't found in its source.** Check formatting, such as dollar signs and trailing commas.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
