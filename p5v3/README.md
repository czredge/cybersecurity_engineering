# P5-V3 · Collection Methods

Stage 5 · Data Engineering · Lesson 57 of 98

*Logs that stay on a hacked machine can be deleted. Collect endpoint, server and network events and get them off the host.*

**Book and video:** chapter P5-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Collect endpoint, server, network, and cloud events, and verify every source arrives.

## Before you start

A disposable lab VM; setup runs as root. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `start.sh`
- `api_pull.py`
- `verify.py`
- `stop.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start the gateway and one agent per role, as the unprivileged user `otelcol`: `sudo bash start.sh`.
2. Fix permission errors without giving the agent root: group membership (`adm`) and an ACL on the files it needs.
3. Add syslog from a network source with rsyslog, and one API pull (`api_pull.py`) or custom collector, with a checkpoint.
4. Run `python3 verify.py` until every source arrives. Record the delay and the method for each.
5. Clean up: `sudo bash stop.sh`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] All six sources arrive.
- [ ] Every agent runs without root.
- [ ] Each source's delay and method are recorded.

## If it doesn't work

- **An agent can't read a log, and logs no error.** Raise its log level. Without the `adm` group, the endpoint agent silently saw nothing.
- **Delays look impossibly small.** Make the verifier match only records sent after each test started.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
