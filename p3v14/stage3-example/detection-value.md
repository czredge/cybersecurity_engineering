# Detection value assessment: ExampleVet (fictional)

Two detection opportunities, prioritized. Every number is labeled **[measured]** (we ran it), **[assumed]** (a stated guess, with whose), or **[estimated]** (calculated from the other two).
Sources: P3-V12 (`evaluate.py`, `cost_model.py`) and P3-V13 (`validate_exfil.sh`), lab runs on 2026-11-02.

## D1: mass change on the client share + canary file (priority 1)

- **Threat:** ransomware encrypting the share (R1, L4 × I5; T1486).
- **Assets:** client records and treatment notes on the share (D1, D2); the business activity is seeing patients and taking bookings.
- **Evidence it works:** caught fast ransomware (B1 + B2) and the slow variant (B2 only) in 7 lab scenarios [measured]. The slow variant was caught only because the canary was among the first 15 files touched: luck, not design [measured].
- **Cost:** 120 audit records, ~168 KB in a lab busy hour [measured] → ~1.4 GB/year [estimated]. Setup 8 h, maintenance 1 h/month [assumed, IT contractor]. ~4 false alarms/year from records migrations at 20 min each [assumed] → ~21 h/year of people time [estimated].
- **Faster or better decisions:** alerts within minutes instead of Monday morning; the record shows which user and process, so the analyst knows which account and host to isolate.
- **Remains undetected:** slow encryption under 20 deletions per window that misses the canary; data theft before encryption (that's D2); encryption on endpoints rather than the share.
- **Benefit [estimated]:** a closed clinic loses $6,000–9,000/day (practice manager's estimate). Earlier detection can shorten an outage only if someone responds; it doesn't reduce the likelihood. No savings are assigned per alert.

## D2: egress volume from the file server to non-allow-listed destinations (priority 2)

- **Threat:** client records stolen before encryption (R7, L4 × I4; T1048.003, and T1030 when split into pieces).
- **Assets:** client records (D1); the clinic's reputation and its obligations to clients if records are published.
- **Evidence it works:** alerted on a direct upload (453 KB) and a 23-piece chunked upload (455 KB); quiet on the offsite backup and an update check; missed an upload to the allow-listed cloud drive until the file server got its own allow-list, then alerted [measured].
- **Cost:** flow records are small; volume not yet measured on a real server [assumed: low]. Setup 8 h, maintenance 1 h/month (allow-list changes) [assumed]. False alarms unknown until a 1-week baseline [assumed: rare].
- **Faster or better decisions:** shows where data went and how much, which decides whether clients must be told; works over HTTPS because it counts bytes, not content.
- **Remains undetected:** uploads to any allow-listed service (T1567.002), slow uploads spread over days below 100 KB per window, exfiltration from endpoints rather than the file server.
- **Benefit [estimated]:** depends on notification and reputational impact, which we can't price reliably. Stated as: reduces the time to know whether records left the building from "unknown" to minutes.

## Why D1 before D2

D1 protects the highest-scoring risk (R1, 20), has tested results on both fast and slow attacks, and its false alarms are rare and predictable. D2 is cheaper to collect but needs a baseline week before the threshold can be trusted.

## Assumptions to check first

1. How often records migrations happen (drives D1's false alarms).
2. Real flow volume and normal destinations from the file server for one week (drives D2's threshold).
3. Who responds to an alert at 2 a.m., and how fast (drives every benefit estimate).
