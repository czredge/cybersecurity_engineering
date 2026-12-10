# Timing metrics: definitions (Stage 8) and INC-0043 values

| Metric | Starts | Ends | INC-0043 |
|---|---|---|---|
| Time to detect (TTD) | first malicious event in the evidence (earliest timeline entry) | alert raised by a detection | 20:59:59Z → 00:40:00Z = **3 h 40 m 01 s** (lab: rules ran over the export afterwards, not live; in production DET-001 runs every 5 min) |
| Time to acknowledge (TTA) | alert raised | case opened, or triage started by a named analyst | 00:40:00Z → 00:41:00Z = **1 m** |
| Time to contain (TTC) | alert raised | containment **verified by tests** (not when commands were typed) | 20:59:59Z → 00:53:08Z = **3 h 53 m 09 s** |
| Time to recover (TTR) | alert raised | systems restored **and verified** (P8-V5) | 00:40:00Z → 01:09:53Z = **29 m 53 s** (from containment: 16 m 45 s; the cloud key caveat in TTC applies) |

- **Included incidents:** confirmed true positives that were opened as cases. Benign true positives and false positives aren't included; count them separately.
- **"MTTR"** is used for "repair", "respond", "recover" and "resolve". This page uses only *recover*, defined above. Don't report an average without saying which.
- **Averages:** report the median and the range with the number of incidents. One incident (as here) is an example, not a trend.
- **Partial containment counts as not contained.** For INC-0043, the cloud key's deactivation couldn't be verified in the lab, so TTC is stated with that caveat (`INC-0043.yaml` A1).
