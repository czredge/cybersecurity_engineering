# P6-V4 · Dashboards and Reporting

Stage 6 · Analytics Platforms · Lesson 67 of 98

*Analysts and executives need different dashboards. Build both from the same security data.*

**Book and video:** chapter P6-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Build analyst and management views from the same definitions, and fix what they could wrongly suggest.

## Before you start

Your P5-V7 store, and a browser. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `metrics.py`
- `build_views.py`
- `check_views.py`
- `dashboard-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Define every metric once in `metrics.py`.
2. Build both views: `python3 build_views.py`. It writes two self-contained HTML pages.
3. Check every number independently: `python3 check_views.py`.
4. Look at every chart as its reader would, and write down what it could wrongly suggest: stale data, partial periods, missing zeros, retention shown as a trend.
5. Fix them, and keep both versions in `dashboard-worksheet.md`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Both views come from the same definitions, and every number checks out.
- [ ] Each misleading chart is listed, with its fix, and both versions kept.

## If it doesn't work

- **Freshness is negative.** Some events are stamped in the future. Exclude them, and show how many.
- **The last bar drops sharply.** It's a partial period. Show complete periods only.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
