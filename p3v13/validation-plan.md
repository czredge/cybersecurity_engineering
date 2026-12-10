# Validation plan: exfiltration from the file server

| Field | Example (ExampleVet) | Yours |
|---|---|---|
| Blind spot | T1048.003 Exfiltration Over Unencrypted Non-C2 Protocol (missed in P3-V12, priority 48) | |
| Risk | R7 client records stolen from the share (L4 × I4 = 16) | |
| Hypothesis | `flow_alert.py` alerts when the file server (10.20.0.5) sends > 100 KB to a destination not on its allow-list | |
| Evidence used | packet capture → bytes per destination (ATT&CK v20 DET0149 / AN0424: Network Traffic Flow) | |
| Scope and authorization | lab VM and namespaces only; fictional data; RoE signed (P3-V8) | |
| Safety | no real data; no internet destinations (198.51.100.0/24 documentation range in a namespace) | |
| Owner, date | IT contractor, 2026-11 (fictional) | |

## Cases and expected results

| # | Case | Expected | Observed | Match? |
|---|---|---|---|---|
| 1 | exfil-direct: tar + one upload to 198.51.100.10 | ALERT | | |
| 2 | offsite-backup: nightly tar to 198.51.100.20 (allow-listed) | quiet | | |
| 3 | exfil-chunked: 20 KB pieces to 198.51.100.10 (T1030) | ALERT | | |
| 4 | update-check: tiny GET to 198.51.100.10 | quiet | | |
| 5 | exfil-cloud: upload to the clinic cloud drive 198.51.100.30 (allow-listed) | ALERT | | |

## Success criteria

- All malicious cases alert; benign cases stay quiet.
- Every miss is recorded in `coverage.csv` with what would fix it.

## After the run

- What matched, what didn't, and why.
- Changes (rule, allow-list, new evidence) and the retest result.
- When this will be repeated (detections decay).
