# Scope: ExampleVet lab security platform (Stage 6 project, worked example)

**Platform:** collection → processing → storage → search → detection → cases, as in `architecture/platform.yaml` (diagram: `architecture/platform.svg`). Configs: `architecture/haproxy.cfg`, `architecture/platform-p6v2.yaml` (the unprotected P6-V2 design, kept for comparison).

**Stand-ins (lab limits).** Elastic wasn't reachable from this lab. PostgreSQL 16 stands in for Elasticsearch (storage, search backend), `search_api.py` for the Kibana/Elasticsearch APIs, `detect.py` for detection rules, two tables for Elastic Security cases. OpenTelemetry Collector contrib 0.164.0 for Elastic Agent/Logstash. Each stand-in was chosen to exercise the same operational question (access boundaries, health, capacity, recovery). Data is fictional (ExampleVet) or generated and labelled.

**Hardware:** one 2-core cloud container, 22.6 GB disk allowance (capacity figures apply only to this).

**Sources of evidence:** P6-V1 to P6-V7 lab runs (2026-11-03/04), plus the detector heartbeat check built and fault-tested for this package (`heartbeat_check.py`, `evidence/detector-heartbeat-test.txt`).
