# P6-V2 · Platform Architecture

Stage 6 · Analytics Platforms · Lesson 65 of 98

*A security platform is more than a SIEM. Diagram one end to end, from data sources to the analyst's screen.*

**Book and video:** chapter P6-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Diagram an end-to-end platform from what actually runs, and test a failure.

## Before you start

A disposable lab VM with PostgreSQL 16 and the OpenTelemetry Collector. Time: about 90 minutes, including the video.

## Files

In this folder:

- `agent.yaml`
- `architecture-worksheet.md`
- `assets.csv`
- `detect.py`
- `diagram.py`
- `evidence/` (12 files)
- `gateway.yaml`
- `identities-2026-11-03.csv`
- `outage.sh`
- `platform.sh`
- `platform.yaml`
- `processor.py`
- `schema.sql`
- `search_api.py`
- `trace.py`

## Steps

The options below are the ones used in the video.

1. Start the platform: `bash platform.sh`, after loading `schema.sql`.
2. Trace one event through every layer: `python3 trace.py`. Record the time at each hop: collected, processed, stored, alerted, case opened.
3. Test a failure: `bash outage.sh` stops the store for 20 seconds during admin logins. Compare processor version 1 (skips) with version 2 (retries).
4. Fill in `platform.yaml`: every component with an owner and what happens when it's down, and every flow with its protocol, port, encryption, and authentication.
5. Draw it: `python3 diagram.py`, then render the Mermaid output.
6. Mark the risks the diagram shows you in `architecture-worksheet.md`.

## About this kit

A small end-to-end platform built from Stage 5 pieces, with labelled stand-ins: OpenTelemetry Collector contrib 0.164.0 (collection; `otelcol-contrib` path in `platform.sh`), `processor.py` (parse + enrich), PostgreSQL 16 (storage, for Elasticsearch), `search_api.py` (search API), `detect.py` (one scheduled rule), cases tables (case management). Fictional ExampleVet data; loopback addresses only.

| Step | Command | Output |
|---|---|---|
| start (new cluster: `initdb -E UTF8`, then `psql -f schema.sql` BEFORE starting) | `bash platform.sh start v2` | `run/*.log` |
| trace one event | `python3 trace.py [SOURCE_IP]` | `evidence/trace-v2.txt`, `evidence/trace-bastion.txt` |
| store outage, processor v1 vs v2 | `bash outage.sh v1` / `v2` | `evidence/outage-v1.txt`, `evidence/outage-v2.txt` |
| diagram | `python3 diagram.py && mmdc -i platform.mmd -o platform.svg` | `evidence/platform.*` |
| stop | `bash platform.sh stop` | |

Build failures kept as evidence: `evidence/trace-run1-sqlascii.txt`, `detect-run1-crash.txt`, `state-after-crash.txt` (SQL_ASCII database; alert without case), `detect-run2-startup-crash.txt`, `trace-run2-no-detector.txt` (detector died at startup; events stored, no alerts).
Deliberately insecure (no TLS, trust auth, unauthenticated API): fixed in P6-V5.

## You're done when

- [ ] You've measured every hop for one event.
- [ ] Every component has an owner and a tested or stated failure behavior.
- [ ] Every flow has its protocol, port, encryption, and authentication, and the risks are marked.

## If it doesn't work

- **An alert appears with no case.** Write the alert and the case in one transaction.
- **Events are stored but nothing alerts.** The detector may have died. Give it a heartbeat, and check it.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
