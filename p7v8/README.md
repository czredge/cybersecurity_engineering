# P7-V8 · Anomaly Detection

Stage 7 · Detection Engineering · Lesson 79 of 98

*Unusual isn't the same as malicious. Investigate an anomaly without jumping to conclusions.*

**Book and video:** chapter P7-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Investigate an anomaly without assuming it's malicious, then evaluate the detector.

## Before you start

Your Stage 5 store, including its retention policy. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `anomaly.py`
- `investigate.py`
- `sensitivity.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Run the detector: `python3 anomaly.py`. Note exactly what was flagged, and against what baseline.
2. Look inside each flag before judging: `python3 investigate.py`. Check real versus generated events, sources, actions, and UTC hours.
3. List benign explanations first, and confirm each with an independent fact, such as the retention log, the partition layout, the DST date, or the hunt record.
4. Test the detector's limits: `python3 sensitivity.py` adds a small attack to an ordinary hour.
5. Write the review: flags, explanations, incidents, and the smallest change it can see.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Each flag has an explanation confirmed by an independent fact, or is marked chance.
- [ ] Malicious flags are separated from benign activity in the same hour.
- [ ] The detector's sensitivity is measured.

## If it doesn't work

- **An hour shows half the events.** Daylight saving time. Select by UTC, not local time.
- **Empty days look like an outage.** Check retention and legal holds before suspecting deletion.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
