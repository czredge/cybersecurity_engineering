# P7-V4 · Detection Logic

Stage 7 · Detection Engineering · Lesson 75 of 98

*Single events, thresholds, sequences, correlation: pick the right detection logic for each attack.*

**Book and video:** chapter P7-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Implement logic that fits each scenario, and test it against labeled cases.

## Before you start

Your P7-V3 specification, the P7-V2 assessed indicators, and your Stage 5 store. Time: about 90 minutes, including the video.

## Files

In this folder:

- `attack_map.py`
- `change_records.csv`
- `cron_lab.sh`
- `DET-001-cron-persistence.yaml`
- `DET-001-v1.yaml`
- `DET-001-v2.yaml`
- `env/` (6 files)
- `evaluate.py`
- `intel-assessment.csv`
- `logic-worksheet.md`
- `out/` (14 files)
- `parse_audit.py`
- `parse_audit_v1.py`
- `rules.py`
- `rules_v1.py`
- `spec_lint.py`

## Steps

The options below are the ones used in the video.

1. For each scenario, say which kind of logic fits, and why.
2. Close what you can of your change requests, and lint the specification again with `spec_lint.py`.
3. Label the positive and negative cases before running anything. The video uses four procedures that must alert and four look-alikes that must not, including a real package install.
4. Run the evaluator: `python3 evaluate.py`. Fix the logic, not the cases, and keep each version.
5. Check the unit of detection: one alert per attacker action.
6. For thresholds, sequences, indicator matches, and correlation, run the rules on your Stage 5 store and record the real results.

## About this kit

Five kinds of detection logic, each on the scenario it fits, run on real lab data (fictional ExampleVet; documentation IPs; `.example` domains). **Lab-only:** `cron_lab.sh` writes real cron files and audit rules as root. Run it only in a disposable VM or container that you own. It removes its own files at the end (marker `P7-V4-LAB`); nothing it installs is scheduled to run, and the cron daemon was not running in the recorded lab.

| Rule | Kind | Scenario | Data |
|---|---|---|---|
| R1 | single event + exclusions | DET-001: new/changed cron job (T1053.003) | `out/cron-events.jsonl` (auditd, this lab) |
| R2 | threshold | ≥ 10 failed logins from one source in 60 s (T1110) | P5-V7 store `logs_auth` |
| R3 | sequence | ≥ 5 failures → success → data access, same user + source, ≤ 2 min (T1110 → T1078 → T1213) | `logs_auth` (login + data_access events) |
| R4 | indicator match | P7-V2 'alert' indicators; domains also match subdomains | IPs in `logs_auth`, domains in `logs_dns` |
| R5 | correlation | R3 alert whose source is an R4 indicator → critical | R3 + `intel-assessment.csv` |

### Run

```bash
sudo bash cron_lab.sh                                   # CR-1 audit watches, P1–P4 positive, N1–N4 negative, cleanup → out/cases.txt, out/audit-cron.txt
python3 parse_audit.py out/audit-cron.txt out/cron-events.jsonl     # 27 events
python3 rules.py   > out/rules-run2.txt                 # needs the P5-V7 Postgres store on 127.0.0.1:5544
python3 evaluate.py > out/evaluate-r1-v2.txt            # R1 alerts vs labelled cases: 8/8
python3 spec_lint.py DET-001-cron-persistence.yaml --today 2026-11-04   # 10/11 pass · 1 open (CR-3)
```

`env/data/enterprise-attack.json` (MITRE ATT&CK v20, attack-stix-data) is not bundled; `spec_lint.py` needs it for the ATT&CK check. Without the P5-V7 store, R2–R5 can't run: `out/` holds the recorded outputs.

### What happened (recorded 2026-11-04 10:22 −05:00)

- **Parser v1 → v2.** For a rename, v1 kept the temporary name (`/etc/cron.d/sedlWGxTh`, `sysstat.dpkg-new`). v2 prefers the CREATE path, then NORMAL, then DELETE (skipping PARENT), and keeps the old name in `file.path.previous`. Both outputs are in `out/`.
- **Rules v1 → v2.** R1 v1 judged each event alone: 7/8 cases (`out/evaluate-r1-v1.txt`). The approved change CHG-0107 still alerted, because `sed -i` writes a temp file and renames it, and only the rename matched the change record. P1 (`crontab -`) gave two alerts (temp file + final). R1 v2 groups all cron events of one process into one change and judges the final files: 8/8, one alert per change.
- **R2–R5** (`out/rules-run2.txt`): 198.51.100.23 had 29 failures in 60 s. Then alice succeeded at 2026-11-03 09:56:38, followed by 40 reads. 198.51.100.23 was an indicator in 3 feeds (confidence 90, 70 hits). exfil.example had 4 DNS hits. R5 raised one alert to critical. The generated 120-day background produced no R2/R3 alerts.
- **Spec.** CR-1 (audit watches on all 7 cron paths) and CR-2 (mapping rows) are closed in `env/`. CR-3 (Stage 5 filter F2 drops cron PAM sessions) stays open: R1 fires at install time without them, but the investigation needs them. `DET-001-cron-persistence.yaml` is v3; v1 and v2 are kept.

Caveats: the auth/web/DNS store mixes the INC-0042 replay and the Stage 5 exfil test with **generated** background (flag `synthetic`); a "0 false positives" result on generated data is weaker than on real traffic. `auid` was unset in every audit event (container without a login session), so R1 reports `user.id`, not the login user.

See `logic-worksheet.md` for the exercise, and for query-language equivalents (**not run**).

## You're done when

- [ ] Every rule states why its kind of logic fits.
- [ ] All labeled cases pass, with one alert per action.
- [ ] Earlier versions and their results are kept.

## If it doesn't work

- **An approved change still alerts.** Judge the final file of a change, not each temporary write.
- **A renamed file shows a temporary name.** Prefer the created name in the parser, and keep the old one alongside.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
