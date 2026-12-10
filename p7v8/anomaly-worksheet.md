# Anomaly worksheet: investigate without assuming maliciousness

For each flag:
1. **What exactly was flagged?** Measure, window, value, baseline, score.
2. **Look inside.** Real vs generated/test, sources, users, actions, UTC span.
3. **List explanations, benign ones first:** data shape (retention, holds, ingestion gaps, partition/time-zone boundaries, start/end of data), clock (DST, NTP), known changes/tests, chance, a real incident.
4. **Confirm with an independent fact** (policy file, change record, test register, calendar, alert). An explanation you can't confirm stays a hypothesis.
5. **Verdict:** data artifact · benign · authorised test · no evidence (chance) · suspicious → hunt · malicious → incident.

Then evaluate the detector: flags vs distinct explanations vs true incidents; the smallest change it can see; what it can't see at all.

| Flag | What | Inside | Explanation | Confirmed by | Verdict |
|---|---|---|---|---|---|
