# P5-V8 · Data Quality and Cost

Stage 5 · Data Engineering · Lesson 62 of 98

*Missing data and runaway costs both kill a security pipeline. Build a health dashboard and justify what you filter.*

**Book and video:** chapter P5-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Build a pipeline health dashboard, and justify your filtering choices.

## Before you start

A disposable lab VM with the OpenTelemetry Collector. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `run.sh`
- `sources.py`
- `health.py`
- `dashboard.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Run the pipeline with no filter: `bash run.sh`. `sources.py` simulates five sources.
2. Measure completeness, freshness, parse failures, and volume per source: `python3 health.py`.
3. Inject at least three faults, such as a silent source, a renamed field, and a clock skew, and show each one alerts.
4. Propose a filter. Prove with use-case tests that it keeps the evidence your detections need, and count its savings.
5. Make sure intentional drops never show up as loss, then build the dashboard: `python3 dashboard.py`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Each injected fault raises an alert.
- [ ] Your filter passes every use-case test, with its savings counted.
- [ ] Intentional drops aren't reported as loss.

## If it doesn't work

- **The filter drops security events.** Some security messages are logged at DEBUG level. Filter by content, not just level.
- **Filtered events count as missing.** The health check must know the filter policy.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
