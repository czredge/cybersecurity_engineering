# P7-V8 · Anomaly Detection

Stage 7 · Detection Engineering · Lesson 79 of 98

*Unusual isn't the same as malicious. Investigate an anomaly without jumping to conclusions.*

**Book and video:** chapter P7-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Investigate an anomaly without assuming it's malicious, then evaluate the detector.

## Before you start

Your Stage 5 store, including its retention policy. Time: about 75 minutes, including the video.

## Files

In this folder:

- `ANOMALY-REVIEW.md`
- `anomaly-worksheet.md`
- `anomaly.py`
- `investigate.py`
- `investigate_v1.py`
- `lifecycle-apply.txt`
- `lifecycle.json`
- `out/` (5 files)
- `sensitivity.py`

## Steps

The options below are the ones used in the video.

1. Run the detector: `python3 anomaly.py`. Note exactly what was flagged, and against what baseline.
2. Look inside each flag before judging: `python3 investigate.py`. Check real versus generated events, sources, actions, and UTC hours.
3. List benign explanations first, and confirm each with an independent fact, such as the retention log, the partition layout, the DST date, or the hunt record.
4. Test the detector's limits: `python3 sensitivity.py` adds a small attack to an ordinary hour.
5. Write the review: flags, explanations, incidents, and the smallest change it can see.

## About this kit

Find volume anomalies in the P5-V7 store (127.0.0.1:5544; read-only queries) and investigate each one without assuming it's malicious.

```bash
python3 anomaly.py       # 16 flags → out/anomalies.json, out/anomaly-run.txt
python3 investigate.py   # what is inside each flag + context (retention, holds, DST) → out/investigate-run.txt
python3 sensitivity.py   # how many extra events before a flag → out/sensitivity.txt
```

- `ANOMALY-REVIEW.md`: verdict per flag, each with the independent fact that confirms it; evaluation; limitations; follow-ups.
- `investigate_v1.py` + `out/investigate-run-v1.txt`: the version that got the DST hour wrong (63 of 123 events).
- `lifecycle.json`, `lifecycle-apply.txt`: the Stage 5 retention policy and the run that applied it (context for A7–A9, A14).
- `anomaly-worksheet.md`: your own review.

The background is generated (seeded, evenly spread). INC-0042 and the Stage 5 collection check are real lab events. Fictional data only.

## You're done when

- [ ] Each flag has an explanation confirmed by an independent fact, or is marked chance.
- [ ] Malicious flags are separated from benign activity in the same hour.
- [ ] The detector's sensitivity is measured.

## If it doesn't work

- **An hour shows half the events.** Daylight saving time. Select by UTC, not local time.
- **Empty days look like an outage.** Check retention and legal holds before suspecting deletion.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
