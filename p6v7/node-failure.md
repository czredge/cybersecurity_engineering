# Node failure: documented effects (ExampleVet lab, 2026-11-04)

**Setup:** 2 sites × 1,000 events/s, OpenTelemetry Collector contrib 0.164.0 agents with persistent queues → HAProxy 2.8 (TCP, health check 1 s, fall 2, rise 2) → gateways A and B. Gateway A stopped at 20 s, started at 50 s, 90 s of load. Every event has a unique ID; `reconcile.py` counts missing and duplicates.

| Test | Change | Failover gap | Agent export failures | Queue growth | Missing / dup | A after restart |
|---|---|---|---|---|---|---|
| e1 (×4 clean runs) | none | ~4 s (agent on A) | 10 | 256 KB → 1 MB | 0 / 0 | healthy at +3 s, **no traffic for the rest of the run** |
| e2 | gateways: `max_connection_age 10s`, grace 5s | ~4 s | 10 | 256 KB → 1 MB | 0 / 0 | traffic 6 s after healthy, then even split |
| e3 | + HAProxy `retries 3`, `option redispatch` | none visible | 0 | — | 0 / 0 | traffic 9 s after healthy |
| e1 run 1 | none | — | — | — | **18,094 / 0** | A looked down early; **unexplained**, raw files overwritten, not reproduced in 5 runs |

**Effects to plan for**
1. A TCP load balancer balances connections, not requests: long-lived gRPC connections stay where they are. After a node returns, the survivor carries everything until connections recycle.
2. Health checks take `fall × inter` to notice a dead node; without redispatch, reconnects during that window fail and agents back off.
3. Persistent agent queues turned every failure here into delay, not loss.
4. Keep raw evidence per run; an unexamined loss stays unexplained.

**Not tested here:** regional ingestion across real regions and cross-cluster search (Elastic not reachable from the lab).
