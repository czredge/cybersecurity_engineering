# P6-V7 · Advanced Distributed Design

Stage 6 · Analytics Platforms · Lesson 70 of 98

*What happens when a node in your SIEM cluster dies? Kill one on purpose and document exactly what breaks.*

**Book and video:** chapter P6-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Test node failure, and document the effects.

## Before you start

A disposable lab VM with HAProxy and the OpenTelemetry Collector. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `ctl.sh`
- `monitor.py`
- `failover.sh`
- `reconcile.py`
- `node-failure.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start two agents with persistent queues, HAProxy, and two gateways: `bash ctl.sh`.
2. Give every event an ID, and measure what reaches each node every second, and what the load balancer sees: `python3 monitor.py`.
3. Kill a node under load: `bash failover.sh`. Record the gap, the queue growth, and missing and duplicate events with `python3 reconcile.py`.
4. Bring the node back, and check that traffic returns to it. Try the video's fixes: a maximum connection age, then retries with redispatch.
5. Keep every run's raw evidence, including runs you can't explain, and write up the results in `node-failure.md`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Each run is reconciled by event ID.
- [ ] You've shown traffic returning to the recovered node.
- [ ] Every run's raw evidence is kept.

## If it doesn't work

- **The recovered node gets no traffic.** Connections are long-lived. Set a maximum connection age on the gateways.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
