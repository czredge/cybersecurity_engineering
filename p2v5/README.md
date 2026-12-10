# P2-V5 · CI/CD

Stage 2 · Automation and AI · Lesson 17 of 98

*Catch broken configurations before they reach a server. Set up a GitHub Actions pipeline that tests every change automatically.*

**Book and video:** chapter P2-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Validate configuration changes automatically, and require the check before merging.

## Before you start

Your GitHub repository from P2-V3, with the files from P2-V1, P2-V2, and P2-V4. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `validate.yml`
- `nginx/default.conf`
- `lab-status.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Copy the kit's `validate.yml` to `.github/workflows/validate.yml`, and its `nginx/default.conf` into your repository. Commit and push.
2. Open a pull request with a deliberate mistake, such as `lsten` in `nginx/default.conf`, or removing the quotes around an array in `lab-status.sh`.
3. In the pull request, open **Checks**, then the failed job's log. Find the cause:

```
nginx: [emerg] unknown directive "lsten" in <file>:<line>
Error: Process completed with exit code 1.
```

4. Fix the mistake, push again, and watch the check pass.
5. In **Settings → Branches**, add a rule for `main` that requires the validate check before merging.

## You're done when

- [ ] You have a failed run, the fix, and a passing run, all recorded.
- [ ] The validate check is required on `main`.

## If it doesn't work

- **The workflow doesn't start.** Check the path: `.github/workflows/validate.yml`, on the branch you pushed.
- **You can't require status checks.** On private repositories, this depends on your GitHub plan. Make the repository public with lab data only, or note the limit.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
