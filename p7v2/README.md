# P7-V2 · Threat Intelligence

Stage 7 · Detection Engineering · Lesson 73 of 98

*Raw threat feeds are full of junk. Clean, score and decide which indicators are worth using.*

**Book and video:** chapter P7-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Normalize and assess a small intelligence feed, then match it against telemetry.

## Before you start

Your Stage 5 store. Time: about 60 minutes, including the video.

## Files

In this folder:

- `allowlist.csv`
- `assess.py`
- `assets.csv`
- `feeds/` (3 files)
- `intel-worksheet.md`
- `match.py`
- `normalize.py`
- `out/` (9 files)

## Steps

The options below are the ones used in the video.

1. Use at least two feeds in different formats. The kit's `feeds/` folder has the video's three fictional feeds: a CSV, a defanged blocklist, and a STIX 2.1 bundle.
2. Normalize: `python3 normalize.py`. It refangs values, works out each type, lowercases hashes and domains, and rejects invalid values. Keep the rejects and the reasons.
3. Assess: `python3 assess.py`. It merges duplicates and scores provenance (independent sources, not rows), confidence, freshness, and context, and checks safety against `assets.csv` and `allowlist.csv`.
4. Match the survivors against your stored telemetry: `python3 match.py`. Let a domain match its subdomains.
5. In `intel-worksheet.md`, record what each hit adds to an investigation.

## About this kit

All three feeds are **fictional**, written for this course, using reserved addresses (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24) and `.example` domains. The two empty-file hashes are real, well-known values (SHA-256 and MD5 of zero bytes). Telemetry for matching: the P5-V7 store on port 5544.

| Step | Command | Output |
|---|---|---|
| normalise (as-is, then refang + validate) | `python3 normalize.py v1` / `v2` | `out/indicators-*.csv`, `out/rejected-*.txt` |
| merge + assess | `python3 assess.py --today 2026-11-04` | `out/assessment.csv`, `out/assessment.txt` |
| match (exact, then with subdomains) | `python3 match.py v1` / `v2` | `out/match-*.txt` |
| what the discards would have matched | queries in the video notes | `out/discarded-would-match.txt` |

The STIX bundle was built and validated with the `stix2` Python library (3.0.2): `pip install stix2`.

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
