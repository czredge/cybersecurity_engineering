# Verification checklist

Split the AI's answer into separate claims: one fact per row. Check each one against a primary source (the man page, the program's own output, official documentation) or a safe test in your lab. Never mark a claim confirmed because it sounds right.

**Question you asked:**

**Date, assistant, and model (if shown):**

| # | Claim | How I checked it (source or test) | Evidence | Result |
| --- | --- | --- | --- | --- |
| 1 | cron runs jobs with a minimal PATH | `strings /usr/sbin/cron \| grep '^/usr/bin:'` | `/usr/bin:/bin` | confirmed |
| 2 | | | | confirmed / false / unverified |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

**Result** is one of:

- **confirmed:** the evidence agrees.
- **false:** the evidence disagrees. Write the correction below.
- **unverified:** you couldn't check it safely. Say what test would settle it.

## Corrected explanation

Rewrite the explanation in your own words, keeping only confirmed claims, and fixing each false one.

## What I'll do differently next time

One or two sentences: which kind of claim was wrong, and how you'll spot it sooner.
