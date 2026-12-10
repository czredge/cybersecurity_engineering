# P2-V11 · Writing Useful Prompts

Stage 2 · Automation and AI · Lesson 23 of 98

*Vague question, vague answer. Turn a fuzzy troubleshooting prompt into one that gets a precise, testable fix.*

**Book and video:** chapter P2-V11 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Turn a vague troubleshooting question into a structured prompt, and test the answer.

## Before you start

Your lab VM with `kev_report.py` from P2-V2. Time: about 45 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `kev_sample.json`
- `prompt-template.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Reproduce a real cron failure. Add this line with `crontab -e`:

```
*/2 * * * * python3 ~/stage1-project/kev_report.py kev_sample.json >> ~/kev.log 2>&1
```

2. Wait two minutes, then read the log:

```
$ tail -n 1 ~/kev.log
ERROR could not load catalog from kev_sample.json: [Errno 2] No such file or directory: 'kev_sample.json'
```

3. Ask an AI assistant the vague version, "my cron job doesn't work", and save the answer.
4. Rebuild the question with the kit's `prompt-template.md`: goal, context (Ubuntu 24.04, the crontab line, the exact error), constraints, one example, and the format you want. Put pasted output between tags or triple backticks.
5. Compare the answers, then test the top hypothesis. From your home directory, as cron runs: `cd ~ && python3 ~/stage1-project/kev_report.py kev_sample.json`.
6. Fix it with an absolute path to the data file, and confirm the next run works. Then remove the line with `crontab -e`.

## You're done when

- [ ] You have both answers, and a note on which parts of the prompt made the difference.
- [ ] You've tested the hypothesis, fixed the job, and removed the crontab line.

## If it doesn't work

- **Nothing appears in `~/kev.log`.** Check the line with `crontab -l`, and wait for the next even minute.
- **The AI blames cron's PATH.** Plausible in general, but not the cause here. Your test in step 5 decides.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
