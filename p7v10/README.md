# P7-V10 · Measuring Detection Value

Stage 7 · Detection Engineering · Lesson 81 of 98

*Did tuning make your detection better or just quieter? Measure its value before and after.*

**Book and video:** chapter P7-V10 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Compare detection value before and after tuning.

## Before you start

Your P7-V6 tuning results and your Stage 5 store. Time: about 60 minutes, including the video.

## Files

In this folder:

- `DET-004-login-after-failures.yaml`
- `out/` (2 files)
- `runcost.py`
- `tune-original.txt`
- `tune-proxy.txt`
- `VALUE-REVIEW.md`
- `value-worksheet.md`
- `value.py`

## Steps

The options below are the ones used in the video.

1. Pick a detection you tuned, and its before and after versions.
2. Measure alerts and test results for both: `python3 value.py`.
3. Measure run cost both as scheduled and as a back-test: `python3 runcost.py`. Test any optimization you think you need, with and without it.
4. Estimate analyst effort as a range, and label every number measured, carried, or assumed.
5. Write `VALUE-REVIEW.md`: what improved, what it cost, what it depends on, and when you'll measure again.

## About this kit

Compare DET-004 before (v1) and after (v5) tuning on the P5-V7 store (127.0.0.1:5544).

```bash
python3 value.py     # alerts, incident caught, 120-day query time, storage, analyst effort (assumed minutes/alert)  → out/value-run.txt
python3 runcost.py   # scheduled-run cost with/without an index; creates and DROPS a temporary index              → out/runcost.txt
```

- `VALUE-REVIEW.md`: the comparison, with every number marked measured / from P7-V6 / assumption.
- `tune-original.txt`, `tune-proxy.txt`, `DET-004-login-after-failures.yaml`: P7-V6 evidence.
- `value-worksheet.md`: template for your own before/after review.

v5 is used for the SQL (v6 needs client.ip, which the store doesn't have). Measurements come from a lab container, so compare the ratios, not the absolute milliseconds. The data is fictional and the background is generated.

## You're done when

- [ ] Every cost has its source marked.
- [ ] Run cost is measured the way the rule runs.
- [ ] The verdict names its dependencies and a date to re-measure.

## If it doesn't work

- **A tuned query is slower.** Check how it runs: scheduled runs and back-tests can differ by an order of magnitude.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
