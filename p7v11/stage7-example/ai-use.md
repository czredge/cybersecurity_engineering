# AI use

This worked example was produced by an AI assistant (Claude) while making the course. All of it is AI-drafted: specs, SQL, Python rules, test cases and this text. The only thing that made it trustworthy was running it. Below are the components and the real mistakes the runs caught.

| Component | How it was validated | What the AI got wrong (caught by a run) |
|---|---|---|
| DET-001 audit parser | parser output compared with raw ausearch records (P7-V4) | v1 kept the temporary name on renames (sedlWGxTh, sysstat.dpkg-new) |
| DET-001 rule logic | labelled cases P1–P4 / N1–N4 (P7-V4) | v1 judged events one by one: a false positive on the approved change and a duplicate for crontab |
| DET-001 syscall list | authorised simulation, variants P5–P8 (P7-V5) | missed renameat2, linkat, symlinkat: mv, hard link and symlink undetected |
| Telemetry health check | compared with `auditctl -l` by hand (P7-V5) | grepped `key=cron_file`, but auditctl prints `-k cron_file`, so it reported 0 rules while all 7 were loaded |
| DET-004 v6 | coverage.py live check (P7-V9) | tuned on a client.ip field that the store doesn't have: blind in practice |
| DET-006 test hygiene | HUNT-001 (P7-V7) | the Stage 5 collection test used exfil.example, a domain also placed in the intel feed: 1 of 2 real matches was our own test |
| Anomaly investigation query | compared with the detector's own grouping (P7-V8) | an ambiguous local time on the DST night: saw 63 of 123 events |
| ES|QL / EQL sketches (P7-V4) | not run (no Elastic) | unknown: labelled "not run" |

Rule followed: nothing went into a detection record without a run whose output is in `evidence/` or `tests/`.
