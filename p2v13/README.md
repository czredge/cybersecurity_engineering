# P2-V13 · AI for IT Work

Stage 2 · Automation and AI · Lesson 25 of 98

*Never run an AI-written script on a server you care about until you've done this. Review it, test it in a lab, then decide.*

**Book and video:** chapter P2-V13 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Review and test an AI-generated script in the lab.

## Before you start

Your lab VM. Take a snapshot first, and install ShellCheck with `sudo apt install -y shellcheck`. Time: about 60 minutes, including the video.

## Files

In this folder:

- `cleanup_draft.sh`
- `cleanup_logs.sh`
- `test_cleanup.sh`

## Steps

1. Ask an AI assistant for a small admin script, such as log cleanup, a disk space alert, or a user report.
2. Read it line by line, run `shellcheck yourscript.sh`, and write down your questions. What happens with no argument? With a filename containing spaces? If a command fails?
3. First, see what the kit's test finds in the video's flawed draft:

```
bash test_cleanup.sh ./cleanup_draft.sh       # failures show what the draft gets wrong
bash test_cleanup.sh ./cleanup_logs.sh        # the reviewed version passes
```

4. Build a throwaway fixture for your own script with `mktemp -d`, using `touch -d` to make old files, and test normal use, missing arguments, odd filenames, and errors.
5. Fix what you find. If the script changes or deletes anything, make it a dry run by default.
6. Save your tests next to the script, and commit both.

## About this kit

- `cleanup_draft.sh` is the AI's five-line draft from the video. It has real bugs, and one of them deletes the wrong files. Never run it directly: run it only through the test.
- `cleanup_logs.sh` is the reviewed version. It's a dry run unless you add `--delete`, and it measures age in exact minutes.
- `test_cleanup.sh` runs twelve checks. The reviewed script passes all twelve; the draft fails seven.

Usage of the reviewed script:

```
bash cleanup_logs.sh DIR [DAYS] [--delete]
bash cleanup_logs.sh /var/log/myapp            # dry run: lists .log files older than 7 days
bash cleanup_logs.sh /var/log/myapp 14 --delete
```

Exit codes: 0 success, 1 `find` or `rm` reported an error, 2 bad usage.

## You're done when

- [ ] ShellCheck is clean, or every warning is explained.
- [ ] Your tests cover normal use, missing arguments, odd filenames, and errors.
- [ ] Anything destructive needs an explicit option.

## If it doesn't work

- **The AI's script is already good.** Then your tests prove it. Keep them; they protect future edits.
- **A test deleted real files.** Tests must only touch a `mktemp -d` folder. Restore your snapshot, and fix the fixture.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
