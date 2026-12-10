# Stage 6 project: brief and hand-in checklist

**Operate a small Elastic-based security platform with verified access controls, health monitoring, capacity notes, and a recovery runbook.**

Stage 6 goal: *operate a secure, reliable platform that makes security evidence usable.* Value connection: measure operating cost, freshness, reliability, and investigation usability. Explain how platform failures can undermine detection capability.

---

## Choose your environment

Use **Elastic** if you can: Elasticsearch + Kibana (or Elastic Security), Elastic Agent/Fleet or Logstash, with security features on. If you can't, use stand-ins that exercise the same questions, and say which and why in `scope.md`. The worked example (`stage6-example/`) had no Elastic access and uses PostgreSQL, the OpenTelemetry Collector and HAProxy; it says so. Continue from **your Stage 5 project**: same sources, same use cases. Fictional or lab data only.

---

## Deliverables and requirements

### 1. Scope: `scope.md`
- [ ] Platform, versions, stand-ins and why, hardware, lab limits.

### 2. Architecture: `architecture/platform.yaml` + diagram (P6-V2)
- [ ] All six layers: collection, processing, storage, search, detection, cases.
- [ ] Every component: owner, and what happens when it's down (from a test where you have one).
- [ ] Every flow: protocol, TLS, authentication.

### 3. Residual risks: `risks.md`
- [ ] Every flow without TLS or authentication is listed (`from → to`), with an owner and a review date.

### 4. Tool roles: `tool-map.csv` (P6-V1)
- [ ] `id, requirement, primary_tool, status, evidence, gap_action`: status `tested`, `claimed` or `partial`; a gap action for every claimed or partial row.

### 5. Access controls: `access-matrix.csv` + `evidence/access-run*.txt` (P6-V5)
- [ ] One test account per role and tenant; at least five must-refuse tests across at least two doors (store, API, UI).
- [ ] The last two runs both pass every boundary. The audit log shows refused requests.

### 6. Health monitoring: `alerts.csv` + `dashboards/` (P6-V4, P6-V6)
- [ ] `id, alert, detects, threshold, fault_test, alert_text, evidence, healthy_evidence, true_condition`.
- [ ] Alerts for delayed data, missing data, capacity, **and the detection engine itself**.
- [ ] Each alert fired in a fault test, and stayed quiet on a healthy run (or the condition is marked as really true).
- [ ] Analyst and management views; every number independently checked.

### 7. Capacity notes: `capacity.md` (P6-V6)
- [ ] A `Hardware:` line. Sustained rate, bytes per event, disk headroom **[measured]**; estimates and assumptions labelled **[estimated]** / **[assumed]**.
- [ ] The sustained-rate run reconciles: 0 missing, 0 duplicates.

### 8. Recovery runbook: `runbook.md` (P5-V7, P6-V7)
- [ ] At least three procedures (e.g. node failure, store loss, detection engine down), each with a measured recovery and `Last tested:` within 12 months.
- [ ] Node failure verified by reconciling event IDs. A "Not tested yet" section.

### 9. Investigation usability: `investigation.md` (P6-V3)
- [ ] One question answered with saved queries; every query and output it cites is in the package.

### 10. Value: `value.md`
- [ ] Operating cost, freshness, reliability, investigation usability, with measured values.
- [ ] How platform failures undermine detection: at least four failures, each with its effect, where you saw it, and the control.

### 11. Decisions and AI use: `decisions.md` (five), `ai-use.md`

---

## Check it

```bash
python3 check_package.py my-package/ --today YYYY-MM-DD
```

Reference runs (real output, `--today 2026-11-04`):

| Package | Result |
|---|---|
| `stage6-example/`, first run | 25/27: the detector alert listed no healthy-run evidence (a real gap in the example), and a checker bug: its bytes-per-event pattern missed "Storage per event … 753 B" |
| `stage6-example/`, fixed | 27/27 |
| `draft-with-mistakes/`, first run | 18/27: caught 8 of 9 planted mistakes; a package with no hardware line passed, because "hardware" also appears in "re-measure on production hardware" |
| `draft-with-mistakes/`, fixed checker | 17/27: all nine |

Built for this package: the detector heartbeat check (`heartbeat_check.py`) and its fault test. Its first run found the detector process alive but not cycling after a database crash recovery; two later runs failed because the PID I killed was a wrapper shell, not the detector. All runs are in `evidence/`.

---

## Using AI

Allowed, with validation. Record each AI-assisted component in `ai-use.md`, with how you checked it and what it got wrong.

## Hand-in

- [ ] The package folder, the checker output, platform versions and hardware.
- [ ] No secrets in configs or evidence: passwords, API keys, private keys, connection strings.

## Assessment

1. **Understanding:** can you explain each layer, what protects it, and what happens when it fails?
2. **Implementation:** does the platform run with the controls in the package?
3. **Verification:** boundary tests twice, alerts fired and quiet, reconciled capacity and failover runs, a timed restore.
4. **Troubleshooting:** when something failed, did you find the cause, or say honestly that you didn't?
5. **Communication:** could another operator follow your runbook?
6. **Judgment:** are residual risks, capacity actions and tool choices justified by the requirements?
