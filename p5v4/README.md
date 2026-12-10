# P5-V4 · Parsing and Normalization

Stage 5 · Data Engineering · Lesson 58 of 98

*Every log source speaks a different language. Normalize them into consistent fields so one search finds everything.*

**Book and video:** chapter P5-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Normalize different sources into consistent fields, and prove the parser with golden samples.

## Before you start

Your lab VM with Python. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `normalize.py`
- `normalize_v2.py`
- `validate.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Pick at least four sources from your collection. Label five golden samples per source in `golden.jsonl` **before** you write a parser: the input, and the exact fields you expect.
2. Map to ECS; put everything else in your own namespace. The worksheet shows how to fetch the ECS field list.
3. Run your parser (or `normalize.py`, then `normalize_v2.py`), then `python3 validate.py`: golden samples, field types, parse rate per source, and one cross-source time check.
4. If an AI drafts your parser, record everything the golden samples caught that it got wrong.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every golden sample passes.
- [ ] Every field's type matches ECS.
- [ ] The cross-source time check agrees within a second.

## If it doesn't work

- **Times are five hours off.** A log without a time zone was read as UTC. Declare the server's zone for that source.
- **A value has strange characters.** Terminal color codes in a log file. Only a golden sample caught this in the video.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
