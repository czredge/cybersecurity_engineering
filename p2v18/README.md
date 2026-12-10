# P2-V18 · Evaluating AI Results

Stage 2 · Automation and AI · Lesson 30 of 98

*"It seems to work" isn't a test. Measure whether your AI tool is actually right by comparing it with known answers.*

**Book and video:** chapter P2-V18 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Compare AI systems against known answers, and choose one for triage with numbers.

## Before you start

Your lab VM. An API key is optional. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `golden.tsv`
- `holdout.tsv`
- `rubric.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Run the harness for the `rules` and `ml` systems, on `golden.tsv` (24 lines) and on `holdout.tsv` (14 lines). The README shows the options.
2. Fill in a results table:

| System | Data | Accuracy | Suspicious recall |
| --- | --- | --- | --- |
| ml | golden.tsv | 0.62 | 5 of 8 |
| rules | golden.tsv | 0.96 | 8 of 8 |
| rules | holdout.tsv | 0.29 | 0 of 5 |

3. With an API key and approval only: run the `llm` system with five repeats, and add its rows. Note which lines change between runs.
4. Score ten answers with `rubric.md` (three things, 0 to 2 each).
5. Write one paragraph: which system would you use for triage, and why? Back it with numbers.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Your table has rows for each system on both files.
- [ ] Your recommendation cites recall, not just accuracy.

## If it doesn't work

- **Your numbers differ from the table.** Check the files and system names. The kit's `RESULTS.md` has the reference output.
- **The llm row varies between runs.** That's what `--repeats` measures. Report the range.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
