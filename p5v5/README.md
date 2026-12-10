# P5-V5 · Enrichment

Stage 5 · Data Engineering · Lesson 59 of 98

*A raw IP address tells you almost nothing. Add the context that turns an alert into an answer.*

**Book and video:** chapter P5-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Add context that improves investigation, and measure it.

## Before you start

Your P5-V4 normalized events. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `enrich.py`
- `enrich_v2.py`
- `check_enrich.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Build three lookups for your lab: assets, identities with a snapshot date, and a small indicator list with confidence and expiry.
2. Enrich your normalized events: `python3 enrich.py`, then `python3 enrich_v2.py`.
3. Report coverage for each lookup with `python3 check_enrich.py`, and list every value that didn't match.
4. Show one triage card before and after enrichment.
5. Show one field that differs between ingest time and query time.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Coverage is reported per lookup, with every unmatched value listed.
- [ ] You have a before and after triage card, and an ingest-versus-query example.

## If it doesn't work

- **Few events match the asset list.** Check address mapping; the lab maps loopback actors to the addresses they play, and tags them.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
