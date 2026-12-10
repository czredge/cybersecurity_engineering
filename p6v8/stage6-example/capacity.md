# Capacity notes

**Hardware:** one 2-core cloud container, 22.6 GB disk allowance. Software as in `scope.md`. Every figure below applies to this hardware only.

| Measure | Value | Label | Evidence |
|---|---|---|---|
| Sustained ingestion, processor v3 | 10,000 events/s for 60 s, p95 lag 0.24–2.54 s, 599,963 written = stored | [measured] | `evidence/run4-v3.csv`, `evidence/reconcile-run4.txt` |
| Limit before the fix (processor v2) | ~7,000 events/s stored at 10,000/s offered; lag to 8.9 s | [measured] | `evidence/ops-run2-v2.txt` |
| Bottleneck found | one database connection per batch (1,501 connects, 7.1 s) + row inserts (9.5 s) | [measured] | `evidence/profile-v2.txt` |
| Above 10,000/s | machine saturated at 20,000/s (≈10,000/s stored) | [measured] | P6-V6 run 3 |
| Storage per event | ≈ 753 B (gateway file 283, source log 135, table + indexes 335) | [measured] | `evidence/capacity.txt` |
| Disk headroom at 10,000/s | 0.8 h | [measured] | `evidence/ops-run4-v3.txt` (H4 DISK) |
| ExampleVet's expected raw log volume | 379 MB/day after filter v2 (P5-V8) | [estimated] | Stage 5 cost.md |
| Expansion raw → stored | ≈ 5.6× (753 ÷ 135) | [assumed]: from lab ratios, not ExampleVet's real mix | |
| Disk headroom at ExampleVet's volume | ≈ 22.6 GB ÷ (0.379 × 5.6 GB/day) ≈ 10 days | [estimated] | |

## Capacity actions
- **C1** Processor v3 (persistent connection + COPY): done, measured above.
- **C2** Disk: rotate the gateway's intermediate file and apply the Stage 5 retention policy to the store; until then, ~10 days of headroom at expected volume. Owner: Security. Due 2026-12-01.
- **C3** Re-measure on production hardware before go-live.
