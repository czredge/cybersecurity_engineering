# Platform value: cost, freshness, reliability, investigation usability

| Measure | Value | Evidence |
|---|---|---|
| **Operating cost** | ≈ 753 B stored per event; ≈ 2.1 GB/day at ExampleVet's estimated volume [estimated]; 2 cores sustain 10,000 events/s [measured] | `capacity.md` |
| **Freshness** | written → stored 0.21–0.27 s; alert/case 3.7–4.7 s (5 s rule schedule) [measured]; p95 lag ≤ 2.5 s at 10,000/s | `evidence/trace.txt`, `evidence/run4-v3.csv` |
| **Reliability** | node failure: 0 missing, 0 duplicates, no gap; store outage: 0 lost; access boundaries 24/24 twice | `evidence/node-failure-reconcile.txt`, `evidence/store-outage.txt`, `evidence/access-run5.txt` |
| **Investigation usability** | INC-0042 answered with 6 saved queries; incident-day query 0.288 ms vs 7.1 ms unbounded; two streams cross-checked | `investigation.md`, `evidence/search-perf.txt` |

## How platform failures undermine detection
| Platform failure | Effect on detection | Seen in | Control |
|---|---|---|---|
| Detector process dies | events keep arriving and look healthy; no alerts at all | `evidence/detector-crash.txt`, `evidence/detector-dead-trace.txt` | H5 heartbeat alert; catch-up on restart |
| Processor falls behind | every alert is late by the lag (8.9 s at 10,000/s with v2) | `evidence/ops-run2-v2.txt` | H1 lag, H2 backlog, H3 behind; processor v3 |
| Node returns but traffic doesn't | survivor carries everything; a second failure stops all ingestion and all detection | P6-V7 test 1 | max connection age, redispatch (RB1) |
| Tenant boundary leak | analysts see, or alert on, another tenant's data | `evidence/access-run4.txt` history (P6-V5 run 1) | FORCE RLS; boundary tests twice |
| Disk full | ingestion stops; detection sees nothing new | `evidence/ops-run4-v3.txt` (H4) | C2 rotation and retention |
