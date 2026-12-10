# P2-V3 · Git and Collaboration

Stage 2 · Automation and AI · Lesson 15 of 98

*Every change to production should be reviewed and reversible. Make your first Git change the way engineering teams do it.*

**Book and video:** chapter P2-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Submit a reviewed configuration change.

## Before you start

Your lab VM, and a free GitHub account. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `lab-status.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. First time only: `git config --global user.name "Your Name"` and `git config --global user.email you@example.com`.
2. Put your Stage 1 project and scripts in a repository, with a `README.md` and a `.gitignore`:

```
cd ~/stage1-project && git init
printf '.env\n*.key\nsecrets/\n' > .gitignore
git add . && git commit -m "Add Stage 1 project and lab scripts"
```

3. Make a change on a branch:

```
git switch -c raise-disk-limit
# edit the disk limit in lab-status.sh
git commit -am "lab-status: warn at 85% disk instead of 90%"
```

4. Create a private repository on GitHub, add it as a remote, and push both branches. GitHub needs a personal access token or an SSH key.
5. Open a pull request, and ask a classmate or mentor to review it. Merge after approval.
6. Show the history: `git log --oneline --graph`.

## You're done when

- [ ] Your repository has a README and a `.gitignore` that excludes secrets.
- [ ] A pull request was reviewed and merged.
- [ ] `git log --graph` shows the branch and the merge.

## If it doesn't work

- **Push asks for a password and fails.** GitHub no longer accepts passwords for Git. Use a personal access token or an SSH key.
- **No reviewer available.** Review your own pull request the next day, and note that self-review is weaker than a second person.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
