# P9-V4 · Detection Architecture

Stage 9 · Security Architecture · Lesson 95 of 98

*Does every risk actually reach a person who can act? Connect risks to logs, detections and response.*

**Book and video:** chapter P9-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Connect risks to collection, detections, and response, and validate each chain.

## Before you start

Your Stage 7 detections and P9-V3 controls. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `detection-map.yaml`
- `pipeline.py`
- `validate.py`
- `coverage.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Write `detection-map.yaml`: for each risk, a behavior, its telemetry requirement (fields, latency, retention), the detection, who is paged, and a test.
2. Run the pipeline: `python3 pipeline.py`. Its first pass is a baseline.
3. Validate on the lab as you find it: `python3 validate.py`. Each behavior is validated, silent, blind, test failed, or not testable.
4. Add a detection that pages when a source goes quiet.
5. Fix each gap in configuration, and prove the fix survives a stop and start.
6. Count coverage from the risks' side: `python3 coverage.py`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every mapped behavior is validated, or its gap is named.
- [ ] Every fix survives a restart.
- [ ] Something pages when the telemetry itself goes quiet.

## If it doesn't work

- **A detection stays silent for one account.** It may have a user name hard-coded. Read the group instead.
- **A behavior is blind after restart.** The watch was added by a test script. Put it in the start script.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
