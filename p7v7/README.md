# P7-V7 · Threat Hunting

Stage 7 · Detection Engineering · Lesson 78 of 98

*Don't wait for alerts. Start a threat hunt from a hypothesis and record what you find.*

**Book and video:** chapter P7-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Investigate a behavior from a hypothesis and record your findings.

## Before you start

Your Stage 5 store, and the P7-V4 alerts. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `HUNT-001-record.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Write a testable hypothesis and the data in scope, including each source's date range.
2. Measure the baseline before looking for anything unusual.
3. Ask one question at a time, and save every query: first-seen addresses, pivots on address, account, and time.
4. Explain anything unusual, and confirm the explanation with an independent fact.
5. Write the record, using `HUNT-001-record.md` as the model: supported or not, what was explained and how, data gaps with owners, and detection ideas.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] The hypothesis could be wrong, and its scope is stated.
- [ ] Every step keeps its query, so the hunt can be re-run.
- [ ] Explanations are confirmed; data gaps and follow-ups have owners.

## If it doesn't work

- **A cluster looks malicious.** Look for machine-made patterns and registered tests before calling it anything.
- **A field doesn't match the raw line.** Trace the enrichment mapping, and list it as a data-quality gap.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
