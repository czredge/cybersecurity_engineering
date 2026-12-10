# P5-V6 · Reliable Ingestion

Stage 5 · Data Engineering · Lesson 60 of 98

*What happens to your logs when the destination goes down? Break it on purpose and prove nothing was lost.*

**Book and video:** chapter P5-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Interrupt a destination, and verify recovery with numbered events.

## Before you start

A disposable lab VM with the OpenTelemetry Collector. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `run.sh`
- `gen.py`
- `check.py`
- `ingestion-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Send numbered events through the pipeline, and stop the destination for 30 seconds: `bash run.sh` runs each experiment. `gen.py` makes the events, and `check.py` counts them.
2. Record, per run: missing, duplicated, and recovery time.
3. Restart the agent during the outage, and record what's lost.
4. Fix whatever loses data, such as a persistent queue, exporter retries, and backpressure instead of dropping, and run it again.
5. In `ingestion-worksheet.md`, write down every limit in your pipeline: how much loss you accept, and when.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every run is recorded with missing, duplicated, and recovery time.
- [ ] Your final configuration loses nothing in the tested outage.
- [ ] Remaining limits are written down.

## If it doesn't work

- **Events from the start of every run are missing.** The destination file was overwritten on restart. Set the exporter to append.
- **The batch step drops data when the queue is full.** Use the exporter's own batching, and block instead of dropping.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
