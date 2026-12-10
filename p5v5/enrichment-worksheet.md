# P5-V5 worksheet — Add context that improves investigation (LAB ONLY)

All context data here is fictional: the inventory, the people, and the threat-intel feed. `normalized.jsonl` is P5-V4's output (302 events).

```bash
python3 check_enrich.py enrich       # v1: user-agent rules as first drafted
python3 check_enrich.py enrich_v2    # v2: rules fixed after labelled-sample validation
```

## 1. Lookups

Build three tables for your own lab:

- **assets**: address and/or host name → type, owner, criticality, zone;
- **identities**, as a dated snapshot: user → name, department, roles, privileged, status;
- **indicators**: value, type, description, **confidence**, provider, first seen, last seen, **expires**.

If your lab uses stand-in addresses (loopback, NAT), map them in a separate, clearly lab-only table and tag every mapped event.

## 2. Enrich and measure coverage

For each lookup report: matched, no match, not applicable. List every value that didn't match. Decide for each: add it to the lookup, or is the mismatch itself the finding? (In the video: 10.40.10.35 isn't in the inventory, and it's where an admin logged in from.)

## 3. Threat intel

- Match domains on the name *and* its parent domains; how many matches would exact-only matching miss?
- Apply expiry. Find an indicator that would match something legitimate if it hadn't expired.
- Write where `confidence`, `first_seen`, `last_seen` go in ECS (`threat.enrichments.indicator.*`).

## 4. AI-assisted rules

If an AI drafts a classifier (user agents, DNS names, process names), score it against labelled samples as **correct / unknown / WRONG**. Then label a **held-out** set the rules were never tuned on, and score again. Report both. Unknown is acceptable; WRONG isn't.

## 5. Ingest time vs query time

Pick one field that changes (account status, asset owner). Enrich the same event with two snapshots and show both values. Say which you store on the event and which you look up during an investigation.

## 6. Cost

Compare sizes before and after enrichment. Which fields would you keep at ingest, and which would you fetch at query time?
