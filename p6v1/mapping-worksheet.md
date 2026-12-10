# P6-V1 worksheet: map tools to monitoring and response requirements

## 1. Requirements (`requirements.csv`)
One row per need, from your own projects: Stage 5 use cases (monitor) and Stage 4/3 response and prevention needs.
`id, kind (monitor|respond|prevent), requirement, from`

## 2. Tools (`tools.csv`)
One row per tool you have or are evaluating, by role (SIEM, EPP, EDR, NDR, XDR, SOAR, host firewall, …).
`tool, role, status (in place|candidate), covers, evidence, notes`
- `covers`: requirement IDs; add `~` for partial coverage (`R2~`) and say what's missing in `notes`.
- `evidence`: starts with `tested:` (a lab result file) or `claimed:` (datasheet, demo, sales call, trial not yet run).
- Use fictional or generic product names in anything you publish.

## 3. Vantage points
Run one test action per use case and record which vantage point saw it: endpoint, network, logs/API, firewall (`run.sh` + `vantage.py`).
Note what each could NOT see, and why (encrypted, dropped before the wire, no user identity, no connector).

## 4. One response action, verified independently
Test at least one containment or blocking action. Verify it from outside the tool that performed it (here: a packet capture counting beacons), and test the release.
Record: time to act, what still got out, whether telemetry kept flowing, what evidence was preserved.

## 5. Results (`python3 map_tools.py`)
- GAP: no tool covers it. CLAIM ONLY: only datasheets cover it. PARTIAL (tested): tested tools cover only part.
- For each requirement: a primary tool and an owner.
- For each claim you rely on: the trial test that will confirm it.

## Questions
1. Which requirement would be lost if you removed each tool (unique contributions)?
2. Which overlap is useful (different vantage), and which is just paying twice?
3. Which caveat (tier, OS, connector, configuration) changes your coverage most?
