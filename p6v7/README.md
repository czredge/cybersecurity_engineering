# P6-V7 · Advanced Distributed Design

Stage 6 · Analytics Platforms · Lesson 70 of 98

*What happens when a node in your SIEM cluster dies? Kill one on purpose and document exactly what breaks.*

**Book and video:** chapter P6-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Test node failure, and document the effects.

## Before you start

A disposable lab VM with HAProxy and the OpenTelemetry Collector. Time: about 75 minutes, including the video.

## Files

In this folder:

- `agent-1.yaml`
- `agent-2.yaml`
- `ctl.sh`
- `failover.sh`
- `gateway-a.yaml`
- `gateway-b.yaml`
- `gateway2-a.yaml`
- `gateway2-b.yaml`
- `haproxy-v1.cfg`
- `haproxy.cfg`
- `loadgen.py`
- `monitor.py`
- `node-failure.md`
- `out/` (58 files)
- `reconcile.py`

## Steps

The options below are the ones used in the video.

1. Start two agents with persistent queues, HAProxy, and two gateways: `bash ctl.sh`.
2. Give every event an ID, and measure what reaches each node every second, and what the load balancer sees: `python3 monitor.py`.
3. Kill a node under load: `bash failover.sh`. Record the gap, the queue growth, and missing and duplicate events with `python3 reconcile.py`.
4. Bring the node back, and check that traffic returns to it. Try the video's fixes: a maximum connection age, then retries with redispatch.
5. Keep every run's raw evidence, including runs you can't explain, and write up the results in `node-failure.md`.

## About this kit

Two collector agents (sites) → HAProxy (TCP) → two collector gateways. Fictional events with unique IDs. Needs OpenTelemetry Collector contrib (path in `ctl.sh`), HAProxy, Python 3.

| Step | Command |
|---|---|
| start / stop everything | `bash ctl.sh start` / `stop` (PID files; never `pkill -f`) |
| failover test (A stopped at 20 s, started at 50 s) | `bash failover.sh NAME` (default gateways) · `GWCONF=gateway2 bash failover.sh NAME` (max connection age) |
| reconcile | `python3 reconcile.py` |

`haproxy-v1.cfg` is the first load balancer config (no retries/redispatch); `haproxy.cfg` is v2. Results: `out/e1-run1*` (the unexplained loss), `out/e1-default*`, `out/e1-rep3*`, `out/e1-rep4*`, `out/e2-maxage*`, `out/e3-redispatch*`, each with a `-run/` folder of raw agent and gateway logs (from e1-default on; the site logs, about 10 MB each, are left out and regenerate with `loadgen.py`). Summary: `node-failure.md`.
Note: e1-rep3/rep4 and e1-default ran with `haproxy-v1.cfg`; e2 too; e3 with `haproxy.cfg`.

## You're done when

- [ ] Each run is reconciled by event ID.
- [ ] You've shown traffic returning to the recovered node.
- [ ] Every run's raw evidence is kept.

## If it doesn't work

- **The recovered node gets no traffic.** Connections are long-lived. Set a maximum connection age on the gateways.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
