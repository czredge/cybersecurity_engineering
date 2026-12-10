# P7-V5 · Detection Validation

Stage 7 · Detection Engineering · Lesson 76 of 98

*A rule that never fires might be broken. Prove when your detection should alert, and when it shouldn't.*

**Book and video:** chapter P7-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Demonstrate when a rule should alert and when it shouldn't, including when telemetry is missing.

## Before you start

Your P7-V4 rules, and a disposable lab VM with auditd. Time: about 90 minutes, including the video.

## Files

In this folder:

- `attack_map.py`
- `change_records.csv`
- `DET-001-cron-persistence.yaml`
- `DET-001-v3.yaml`
- `env/` (6 files)
- `evaluate.py`
- `health.py`
- `out/` (24 files)
- `parse_audit.py`
- `r1.py`
- `r1_v1.py`
- `sim-plan.yaml`
- `simulate.sh`
- `spec_lint.py`
- `validate_r23.py`
- `validation-worksheet.md`

## Steps

The options below are the ones used in the video.

1. Write and approve the simulation plan in `sim-plan.yaml`. `simulate.sh` checks it first and refuses to run outside the plan.
2. Label every case before the run: regression procedures, new variants, negatives, and missing-telemetry cases.
3. Run the simulation, then `python3 evaluate.py`. Fix the logic (`r1.py`), not the tests, and run again.
4. Add the health rule: `python3 health.py`. Check that it finds the gaps, and check the checker.
5. Test the edges of thresholds and sequences with labeled fixtures: `python3 validate_r23.py`.
6. Remove a source, and see what the rules do.
7. Write accepted false positives and blind spots into the specification.

## About this kit

Validating DET-001 (rule R1) and the P7-V4 rules R2/R3 against cases labelled **before** each run. The cases cover the original procedures, new variants, look-alike negatives, edge values and missing telemetry. All data is fictional (ExampleVet).

**Lab-only.** `simulate.sh` writes harmless cron entries (`/bin/true`, marker `# P7-V5-LAB`), removes audit rules and stops/starts auditd. It refuses to run unless `sim-plan.yaml` is approved, the host is in scope and the clock is inside the approved window. Edit the plan for your own lab. The approval in it is a stand-in: in a real organisation, the system owner signs, not the tester.

### Run

```bash
sudo bash simulate.sh                                            # → out/cases.txt (with telemetry health per case), out/audit-cron.txt
python3 parse_audit.py out/audit-cron.txt out/cron-events.jsonl
python3 r1.py out/cron-events.jsonl out/r1-alerts.json
python3 evaluate.py out/cases.txt out/r1-alerts.json            # PASS / FAIL / UNKNOWN (telemetry missing)
python3 evaluate.py out/cases.txt out/r1-alerts.json --naive    # the P7-V4 evaluator: ignores health
sudo python3 health.py START END                                 # R0: gaps from the audit system's own records
python3 validate_r23.py                                          # R2/R3 edges on synthetic fixtures + missing data_access (P5-V7 store, port 5544)
python3 spec_lint.py DET-001-cron-persistence.yaml --today 2026-11-04
```

### What happened (2026-11-04, 13:51–13:54 −05:00, SIM-2026-011)

| Run | Change | Result |
|---|---|---|
| 1 (`out/run1/`) | — | Health check bug: grepped `key=cron_file`, but `auditctl -l` prints `-k cron_file`, so it showed `rules=0` for every case even with all 7 rules loaded. Discarded. |
| 2 (`out/run2/`) | health check fixed | R1 v1: P5 `mv` (renameat2), P7 hard link (linkat), P8 symlink (symlinkat) missed; N2 `touch` false positive. The naive evaluator scored M1/M2 as FAIL: 8 pass · 6 fail. Health-aware: 8 pass · 4 fail · 2 unknown. While auditd was stopped, the kernel wrote the M2 record only to the kernel log (`out/run2/kernel-log-m2.txt`, dmesg), not audit.log. |
| 3 (`out/`) | r1.py v2: full write-syscall list | 11 pass · 1 fail (N2 touch, **accepted**) · 2 unknown. `health.py` found both gaps (`out/health-run3.txt`). |

Notes:
- `out/health-run3-incl-cleanup.txt` includes the planned cleanup at 13:54:04 (rules removed after the test), shown as an open gap. That is correct behaviour: in production it should alert.
- R2/R3 (`out/validate-r23.txt`): 8/8 edge cases behave as specified. B3 (slow guessing), B4 (10 sources) and S4 (address change) don't alert **by design**, and they are attacks, so they are recorded as blind spots. R3 on the real INC-0042 data gives 1 alert, but 0 when the 44 data_access events are dropped, with no error.
- DET-001 v4 (`DET-001-cron-persistence.yaml`; v3 kept): wider syscall list, R0 health dependency, accepted false positive, blind spots, validation evidence. Lint: 10/11, CR-3 still open.
- The fixtures in schema `validation` are synthetic, inserted for this test only (`DROP SCHEMA validation CASCADE` removes them). The R3 "real data" mixes the INC-0042 replay with generated background.
- `env/data/enterprise-attack.json` (ATT&CK v20) is not bundled; spec_lint needs it.

## You're done when

- [ ] Every case is labeled before the run.
- [ ] Variants and edges are tested.
- [ ] Missing-telemetry cases are reported as unknown, with the health rule's evidence.
- [ ] Accepted false positives and blind spots are in the specification.

## If it doesn't work

- **Variants are missed.** The rule's syscall list only has what earlier procedures used. Add every syscall that can create, replace, link, or change a file.
- **The health check says zero rules.** Check its output format: `auditctl -l` prints `-k`, not `key=`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
