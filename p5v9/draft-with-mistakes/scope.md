# ExampleVet — Stage 5 security data pipeline (worked example, fictional)

## What the pipeline must answer
The Stage 4 residual table left monitoring needs; seven use cases in `collection-plan.csv` turn them into evidence requirements (ATT&CK v20 IDs per use case). The P5-V1 investigation (account takeover, then client lookups) is UC7.

## Architecture
| Stage | Component | Config | Module |
|---|---|---|---|
| Collect | OpenTelemetry Collector agents (server, endpoint), rsyslog (router), API pull (cloud), custom collector (restic) | `pipeline/agent-server.yaml`, `pipeline/agent-endpoint.yaml`, `pipeline/rsyslog-router.conf`, `pipeline/gateway.yaml` | P5-V3 |
| Parse | ECS 9.5.0 normalizer, 11 sources | `pipeline/normalize_v3.py` | P5-V4 + this package |
| Enrich | asset, identity (dated), threat intel | `pipeline/enrich_v2.py` | P5-V5 |
| Ingest | persistent sending queue, retries | `pipeline/agent-persistent-queue.yaml` | P5-V6 |
| Store | daily partitions, retention, holds, snapshots | `pipeline/lifecycle.json` | P5-V7 |
| Quality | health checks + dashboard; filter v2 | `pipeline/agent-filter-v2.yaml`, `evidence/pipeline-health.html` | P5-V8 |

## Lab limits (stated, not hidden)
- Elastic Agent, Logstash and Elasticsearch weren't reachable from the lab; the same jobs are done with the OpenTelemetry Collector, Python, PostgreSQL 16 and an S3 emulator.
- The cloud audit source is moto's request recorder (stand-in for CloudTrail). Lab actors use loopback addresses, mapped in enrichment.
- P5-V8's sources were simulated; every other source is real lab traffic.
