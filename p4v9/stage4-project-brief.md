# Stage 4 project: brief and hand-in checklist

**Secure a small application environment.** Provide configuration evidence, control validation, remediation records, and recovery procedures.

Stage 4 goal: *implement preventive controls and verify that they reduce the intended risks.* Use hardening benchmarks as implementation references; explain each control, its operational implications, and any justified exceptions. Connect controls to attacker behaviour, identify the monitoring that remains necessary, and explain the risk reduction you sought.

---

## Choose your environment

Start from **your Stage 3 project**: the same environment, its risk register and ATT&CK mapping. Stage 3 said what to do; Stage 4 does it and proves it. You need a lab where you can actually change configuration and run tests:

- your Stage 2 lab server and its service;
- the P4-V4 booking app (or your own small app) on a VM or in a container;
- a home lab (NAS, a self-hosted app, a reverse proxy);
- a cloud free tier **or** a local emulator (say which: emulators don't enforce everything).

**Not ExampleVet.** `stage4-example/` is the worked example, assembled from the real outputs of P4-V1 to P4-V8. Use it to see the shape.

Fictional or lab data only; reserved domains (`example.com`, `.example`, `.test`) and private or documentation IP ranges. No real credentials anywhere, including in evidence files.

---

## Deliverables and requirements

### 1. Scope: `scope.md`
- [ ] The components, where they run, and the trust boundaries.
- [ ] Which Stage 3 risks you're addressing (and any new ones).
- [ ] The benchmarks and guides you used as references, with versions. What's out of scope.

### 2. Risks: `risks.csv`
- [ ] `id, risk, L, I, L2, I2, basis_for_L2_I2`: scores 1–5 before and after **implementation**.
- [ ] Every after-score cites the validations that justify it. Residual never higher than inherent.

### 3. Controls: `controls.csv` (P4-V1 to P4-V8)
- [ ] `id, control, area, type, risks, techniques, benchmark_ref, operational_impact, owner, status, validations`.
- [ ] `benchmark_ref` names the benchmark and section, or says `none:` and why.
- [ ] `operational_impact`: what it costs or breaks, and for whom.
- [ ] Status: `implemented`, `partial`, `planned` or `excepted`.
- [ ] Every risk scoring 15 or more has an implemented preventive control.

### 4. Exceptions: `exceptions.csv`
- [ ] `id, control, deviation, reason, compensating, owner, approved_by, expires`.
- [ ] A compensating control, an approver who isn't the owner, and an expiry date within 12 months. "Permanent" isn't an expiry.

### 5. Validation: `validation.csv` + `evidence/`
- [ ] `id, control, test, kind, expected, observed, result, evidence, date, remediation`.
- [ ] Every implemented control has at least one **negative** test: something that must be refused or caught. A config file that *says* the right thing is a positive test.
- [ ] Observed results come from the evidence file, which is in the package. Text output beats screenshots.
- [ ] Every failed test links to a remediation record.

### 6. Remediation records: `remediation/*.md` (P4-V8)
- [ ] At least one record, using `VULN-template.md` (P4-V8 kit) or equivalent: status, priority with reasons, validation, attempts including failures, verification evidence, follow-ups, timeline.
- [ ] A closed record cites evidence files inside the package.

### 7. Recovery: `recovery.md` (P4-V5)
- [ ] RTO and RPO targets; numbered procedures for your most important system.
- [ ] At least one restore or rebuild **tested**, with the time **[measured]**, and `Last tested: YYYY-MM-DD` within 12 months.
- [ ] What the test found, and what's not yet tested.

### 8. Residual risk: `residual.md`
- [ ] Every risk: before → after, and why it isn't lower.
- [ ] A table of ATT&CK techniques: status after Stage 4 (prevented, harder, recoverable, unchanged) and the monitoring need each leaves for Stage 5. IDs valid in the ATT&CK version you name.

### 9. Decision log: `decisions.md`
- [ ] Your five most important decisions (`## ` each): what you chose, the alternatives, why, and what would change your mind.

---

## Check it

```bash
python3 check_package.py my-package/ --attack data/enterprise-attack.json
```

It checks structure, cross-references and evidence links: files present, scores, high-risk coverage, negative tests, evidence files, exception expiry, closed records with evidence, recovery test date, ATT&CK IDs, decisions, identifiers and secrets. It doesn't judge quality.

Reference runs (real output, `--today 2026-11-03`):

| Package | Result |
|---|---|
| `stage4-example/`, first assembly | 19/22: C4 and C9 had only positive tests; the VULN record cited lab file names not in the package; and a checker false positive on `user@127.0.0.1` (fixed in the checker) |
| `stage4-example/`, fixed | 22/22 |
| `draft-with-mistakes/` | 13/22, all eight planted mistakes. The first version of the checker missed two (a Redis password pasted as `requirepass …`, and a "permanent" exception's expiry); both rules were added. |

Practice: fix `draft-with-mistakes/` until it passes, and explain each fix.

---

## Using AI

Allowed, with verification (Stage 4: validate generated configuration in a lab). If an AI drafted a configuration or script:

- [ ] run it in the lab and keep the real output as evidence;
- [ ] record in the decision log what it got wrong (a wrong option, a broken service, a check that passed for the wrong reason) and how you found out.

---

## Hand-in

- [ ] The package folder and the `check_package.py` output.
- [ ] The ATT&CK version you validated against.
- [ ] No secrets, real personal data or production identifiers, including inside evidence files and screenshots.

## Assessment

The same six questions as every stage:

1. **Understanding:** can you explain each control, what it stops, and what it costs?
2. **Implementation:** is it actually configured, and does the package meet the requirements?
3. **Verification:** do negative tests, evidence files and a tested recovery prove it?
4. **Troubleshooting:** when a test failed or a fix didn't work, did you investigate and record it?
5. **Communication:** could someone else re-run your validation and reach the same results?
6. **Judgment:** are exceptions justified, residual risk honest, and monitoring needs clear?
