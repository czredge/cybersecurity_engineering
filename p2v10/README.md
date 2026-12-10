# P2-V10 · Understanding LLMs

Stage 2 · Automation and AI · Lesson 22 of 98

*Ask an AI the same question twice and get two answers. Learn how LLMs really work, and how missing context changes the result.*

**Book and video:** chapter P2-V10 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Show how missing context changes an answer, and measure which context matters most.

## Before you start

Your lab VM and an AI assistant. Time: about 45 minutes, including the video.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

1. Take a snapshot, then break nginx with the P1-V11 typo (`lsten`).
2. Start a **new** conversation with an AI assistant, so earlier messages don't leak in.
3. Ask in three rounds, and save each answer. Round 1: "Why won't my web server start?" Round 2: add the exact `sudo nginx -t` output. Round 3: add what you changed, and in which file.
4. Score each round, and estimate the tokens you added (characters ÷ 4):

| Round | Context added | Tokens (est.) | Correct? | Specific? | Testable in my lab? |
| --- | --- | --- | --- | --- | --- |
| 1 | None | 0 | | | |

5. Fix the typo and verify, as in P1-V11.

## You're done when

- [ ] You have three scored answers, with token estimates.
- [ ] You've named the piece of context that made the biggest difference.

## If it doesn't work

- **Round 1 is already correct.** Some assistants guess well. Score it anyway: was it specific to your system, and could you test it?
- **The assistant remembers earlier chats.** Turn off memory for this test, or use a fresh account or project.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
