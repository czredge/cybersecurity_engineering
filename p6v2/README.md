# P6-V2 · Platform Architecture

Stage 6 · Analytics Platforms · Lesson 65 of 98

*A security platform is more than a SIEM. Diagram one end to end, from data sources to the analyst's screen.*

**Book and video:** chapter P6-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Diagram an end-to-end platform from what actually runs, and test a failure.

## Before you start

A disposable lab VM with PostgreSQL 16 and the OpenTelemetry Collector. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `platform.sh`
- `schema.sql`
- `trace.py`
- `outage.sh`
- `platform.yaml`
- `diagram.py`
- `architecture-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start the platform: `bash platform.sh`, after loading `schema.sql`.
2. Trace one event through every layer: `python3 trace.py`. Record the time at each hop: collected, processed, stored, alerted, case opened.
3. Test a failure: `bash outage.sh` stops the store for 20 seconds during admin logins. Compare processor version 1 (skips) with version 2 (retries).
4. Fill in `platform.yaml`: every component with an owner and what happens when it's down, and every flow with its protocol, port, encryption, and authentication.
5. Draw it: `python3 diagram.py`, then render the Mermaid output.
6. Mark the risks the diagram shows you in `architecture-worksheet.md`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] You've measured every hop for one event.
- [ ] Every component has an owner and a tested or stated failure behavior.
- [ ] Every flow has its protocol, port, encryption, and authentication, and the risks are marked.

## If it doesn't work

- **An alert appears with no case.** Write the alert and the case in one transaction.
- **Events are stored but nothing alerts.** The detector may have died. Give it a heartbeat, and check it.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
