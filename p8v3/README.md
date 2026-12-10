# P8-V3 · Case Management

Stage 8 · Operations and Response · Lesson 85 of 98

*If it isn't written down, the next shift can't continue it. Build an incident record that survives a handover.*

**Book and video:** chapter P8-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Write a complete incident record that survives a handover.

## Before you start

Your P8-V2 timeline and evidence. Time: about 75 minutes, including the video.

## Files

In this folder:

- `case_check.py`
- `change_records.csv`
- `evidence/` (7 files)
- `evidence-register.csv`
- `evidence.py`
- `INC-0043.md`
- `INC-0043.yaml`
- `out/` (10 files)
- `parse_audit.py`
- `r1.py`
- `render_case.py`

## Steps

The options below are the ones used in the video.

1. Open the case from the alert, with the time you became aware and the severity with its reason.
2. Register the evidence: `python3 evidence.py`. Keep read-only copies, and log what your own investigation touched.
3. Write the timeline and findings in `INC-0043.yaml`, citing evidence IDs, with confidence for each finding and a list of unknowns.
4. Name an incident lead and owners, and give every action an owner, a due time in UTC, and a status.
5. Escalate every trigger the record states, with a time and a decision.
6. Write the handover: the state in one line, the next three actions, open questions, and current risks.
7. Check the record: `python3 case_check.py INC-0043.yaml`.

## About this kit

Turn the P8-V2 investigation into a complete incident record, INC-0043.

```bash
python3 evidence.py register     # hash + read-only copies of the P8-V2 collected/ files → evidence-register.csv, evidence/
python3 evidence.py verify       # re-hash against the register
python3 evidence.py reexport     # export cred_read audit records again and compare (2 new records: our own investigation)
python3 case_check.py INC-0043.yaml
python3 render_case.py INC-0043.yaml > INC-0043.md
```

- `INC-0043.yaml`: the record (source of truth). `INC-0043.md`: the readable version. `case-template.yaml`: blank.
- `out/INC-0043-draft1.yaml` + `out/case-check-run1.txt`: the first draft scored 11/13.
  - Two times were unquoted, so YAML turned them into datetime objects, not the stated UTC strings.
  - There was no escalation for "audit logging disabled" or "credentials stolen", although the record itself names both.
  - Run 2 scored 13/13.
- `r1.py` + `parse_audit.py` (from P7-V5): DET-001 run over the collected cron audit export gives the alert that opens the case (vetadmin crontab, 21:00:03Z). The lab runs rules over exports, not live, so "raised" is when that run happened.
- `case_check.py` needs `ausearch` and the lab audit log for the investigator-activity check.

LAB: a simulated compromise (SIM-2026-012). Roles marked "(lab stand-in)" are not real people. All keys, names and data are fictional.

## You're done when

- [ ] Every evidence file is registered, and its hash still matches.
- [ ] Every finding cites evidence and has a confidence level.
- [ ] Every trigger has an escalation, every action has an owner, and the checker passes.

## If it doesn't work

- **Times become datetime objects.** Quote times in YAML.
- **A list item turns into a key and a value.** Quote any list item that contains a colon.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
