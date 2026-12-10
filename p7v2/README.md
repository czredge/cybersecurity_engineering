# P7-V2 · Threat Intelligence

Stage 7 · Detection Engineering · Lesson 73 of 98

*Raw threat feeds are full of junk. Clean, score and decide which indicators are worth using.*

**Book and video:** chapter P7-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Normalize and assess a small intelligence feed, then match it against telemetry.

## Before you start

Your Stage 5 store. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `normalize.py`
- `assess.py`
- `assets.csv`
- `allowlist.csv`
- `match.py`
- `intel-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Use at least two feeds in different formats. The kit's `feeds/` folder has the video's three fictional feeds: a CSV, a defanged blocklist, and a STIX 2.1 bundle.
2. Normalize: `python3 normalize.py`. It refangs values, works out each type, lowercases hashes and domains, and rejects invalid values. Keep the rejects and the reasons.
3. Assess: `python3 assess.py`. It merges duplicates and scores provenance (independent sources, not rows), confidence, freshness, and context, and checks safety against `assets.csv` and `allowlist.csv`.
4. Match the survivors against your stored telemetry: `python3 match.py`. Let a domain match its subdomains.
5. In `intel-worksheet.md`, record what each hit adds to an investigation.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every indicator is normalized, or rejected with a reason.
- [ ] Each one is marked alert, watch, or discard, with the reason.
- [ ] No indicator matches your own assets or allow-list.
- [ ] Each hit says what it adds to an investigation.

## If it doesn't work

- **A defanged value never matches.** Refang it first: `[.]` becomes `.`.
- **A domain indicator misses activity.** Match subdomains too: an indicator for a zone covers every name in it.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
