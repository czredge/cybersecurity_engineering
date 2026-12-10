# P2-V14 · AI APIs

Stage 2 · Automation and AI · Lesson 26 of 98

*Thousands of log lines, no time to read them. Use Python and an AI API to classify them automatically.*

**Book and video:** chapter P2-V14 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Use Python to classify synthetic log messages through an AI API.

## Before you start

Your lab VM. An API key is optional; everything except the real run works without one. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `classify_logs_api.py`
- `sample_logs.txt`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Install the SDK: `python3 -m pip install --user anthropic`. On Ubuntu, use a virtual environment if pip refuses.
2. See the request without sending anything:

```
python3 classify_logs_api.py sample_logs.txt --dry-run
```

   Read the model, the system prompt, the numbered log lines, and the JSON schema.
3. Run it against the local fake API: `python3 classify_logs_api.py sample_logs.txt --mock`.
4. Force a 429 and a 529 with the mock's error option, and confirm the exit code isn't zero: `echo $?`.
5. With an API key and approval only: `export ANTHROPIC_API_KEY=...`, then run it for real. Record the tokens and the estimated cost. Set the price constants from the provider's current pricing page first.
6. Label the lines yourself, and note every label you disagree with, and why.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] You've read a dry-run request, and run the mock.
- [ ] Forced errors give a non-zero exit code.
- [ ] If you ran it for real: tokens, cost, and your disagreements are recorded.

## If it doesn't work

- **`401 authentication_error`.** The key is wrong or missing. Check the variable with `echo ${ANTHROPIC_API_KEY:0:7}`, which shows only the start.
- **Labels come back in odd capitals.** The script lowercases them before checking, because the documentation warns this can happen.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
