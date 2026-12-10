# Coverage and validation summary (from P7-V9 `coverage.py`, run 2, 2026-11-04)

| Detection | Type | Status | Failing dependency | Last validation |
|---|---|---|---|---|
| DET-001 | behaviour | DEGRADED | filter F2 (CR-3) | 2026-11-04 (P7-V5) |
| DET-002 | behaviour | ACTIVE | — | 2026-11-04 (P7-V5) |
| DET-003 | behaviour | DEGRADED | data_access not continuous | 2026-11-04 (P7-V5) |
| DET-004 | behaviour | ACTIVE at v5 · v6 BLIND | client.ip not collected | 2026-11-04 (P7-V6) |
| DET-006 | indicator | ACTIVE | — (intel ages: exfil.example 20 d) | 2026-11-04 (compare) |

**As found** the same day, every detection was BLIND (store down, auditd stopped, 0/7 watches) after a container restart (`evidence/coverage-run2-restored.txt` shows the restored state; P7-V9 kit has run 1).

| ATT&CK (v20) | Detections | Coverage |
|---|---|---|
| T1110 | DET-002 (ACTIVE), DET-003, DET-004, DET-006 | covered |
| T1078 | DET-003 (DEGRADED), DET-004 | partial |
| T1053.003 | DET-001 (DEGRADED) | partial |
| T1213 | DET-003 (DEGRADED) | partial |
| T1071.004 | DET-006 (indicator only; DNS client unknown) | partial |
| T1053.006, T1048, T1021.004 | none | not covered (blind spots) |
