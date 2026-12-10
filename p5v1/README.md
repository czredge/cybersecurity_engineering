# P5-V1 · Telemetry Fundamentals

Stage 5 · Data Engineering · Lesson 55 of 98

*In an investigation, if it wasn't logged, it didn't happen. Learn which evidence you need before an incident starts.*

**Book and video:** chapter P5-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Identify the evidence an investigation requires, and close the gaps.

## Before you start

Your lab VM with nginx and Python. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `scenario.sh`
- `investigate.py`
- `telemetry-worksheet.md`
- `portal_v2.py`
- `nginx-v2.conf`
- `investigate_v2.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start the lab (proxy, portal, and metrics scraper) as the README shows, then replay the scenario: `bash scenario.sh`.
2. Run `python3 investigate.py`, and fill in the matrix in `telemetry-worksheet.md`: for each question and source, **yes**, **partial**, **no**, or **wrong**.
3. Write evidence requirements that close the gaps, with a reason for each, such as "the app log records the real client address".
4. Run version 2 (`portal_v2.py` with `nginx-v2.conf`), replay the scenario, and check every answer with `python3 investigate_v2.py`.
5. Pick one more question the ticket could raise, and name the source that would answer it.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] The matrix is complete for version 1 and version 2.
- [ ] Each requirement has a reason, and version 2 answers every question.

## If it doesn't work

- **Every client address is 127.0.0.1.** That's the version 1 finding. Version 2 fixes it with `ProxyFix`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
