# P6-V3 · Search and Analytics

Stage 6 · Analytics Platforms · Lesson 66 of 98

*An investigation is a series of questions. Learn to answer them fast with SIEM searches.*

**Book and video:** chapter P6-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Answer an investigation question from collected data, with every query and output kept.

## Before you start

Your P5-V7 store. Time: about 60 minutes, including the video.

## Files

In this folder:

- `investigation-answer.md`
- `out/` (12 files)
- `perf.sh`
- `queries/` (11 files)
- `run_all.py`
- `search-worksheet.md`

## Steps

The options below are the ones used in the video.

1. Write the question first. For INC-0042: was alice's account taken over? If so, when, from where, and which client records were read?
2. Before each query, write its filter in AND, OR and NOT on your worksheet. In the video's SQL, the filter goes in the `WHERE` clause.
3. Run the saved queries in order (narrow, aggregate, pivot, timeline, scope), or all at once with `python3 run_all.py`. Keep every output.
4. Cross-check counts between independent streams, such as web requests against authentication-log searches.
5. Measure the effect of a time range with `bash perf.sh`.
6. Write the answer in `investigation-answer.md`, including what the data can't tell you. Here, which client records were returned isn't logged: that's a collection gap for the Stage 5 plan.

## About this kit

Data: the P5-V7 PostgreSQL store (`logs_auth`, `logs_web`, `logs_dns`; 120 days, mostly generated background `synthetic = true`; the incident-day events are real lab output from P5-V1/P5-V5). Start it on port 5544 as in P5-V7. Fictional ExampleVet data; 198.51.100.23 is a documentation address.

| File | What |
|---|---|
| `queries/q1-sources.sql` … `q6-scope.sql` | the investigation, final versions |
| `queries/q4-pivot-v1.sql`, `q5-timeline-v1.sql`, `q5-timeline-v2.sql`, `q6-scope-v1.sql` | earlier versions with the mistakes, kept |
| `queries/elastic-equivalents.md` | ES|QL / KQL / EQL translations (NOT RUN: Elastic not reachable) |
| `run_all.py` | re-runs the final queries through the database API → `out/api-run.txt` |
| `perf.sh` | time range vs partitions scanned → `out/perf.txt` |
| `investigation-answer.md` | the answer, claims table, confidence and gaps |
| `search-worksheet.md` | the method, for your own question |
| `out/` | every real output |

## You're done when

- [ ] Every finding is backed by a saved query and its output.
- [ ] Counts agree across streams, or the difference is explained.
- [ ] The answer states what the data can't show.

## If it doesn't work

- **Counts in two streams disagree.** Check for double logging, and for generated background data labeled synthetic.
- **The timeline splits into fragments.** Timestamps have different precision. Group per stream, and add a tie-breaker.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
