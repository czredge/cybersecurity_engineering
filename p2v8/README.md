# P2-V8 · Technical Communication

Stage 2 · Automation and AI · Lesson 20 of 98

*The best fix is useless if nobody can repeat it. Write procedures with implementation, verification and rollback steps people will actually follow.*

**Book and video:** chapter P2-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Write implementation, verification, and rollback procedures that someone else can follow.

## Before you start

Your lab VM and repository. Time: about 60 minutes, plus time with a classmate.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `change-record-template.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Open the kit's `change-record-template.md`. It includes a worked example: moving lab-web into its container.
2. Choose a real change in your lab, such as running lab-web from the P2-V4 container on port 80.
3. Write the **implementation**: numbered steps, each with the exact command and the expected result.
4. Write the **verification**, with evidence. For example:

```
curl -s -o /dev/null -w '%{http_code}\n' http://localhost    # expect 200
docker logs lab-web | tail -1                                # your request appears
```

5. Write the **rollback**, and test it before the change.
6. Swap with a classmate. They follow your procedure exactly, including the rollback, and note every place they got stuck or had to ask.
7. Fix those places, and commit the change record.

## You're done when

- [ ] A classmate completed your implementation, verification, and rollback without asking a question.
- [ ] Your change record is in Git.

## If it doesn't work

- **Your classmate asked questions.** Each question is a defect in the procedure. Add the missing command, expected result, or decision point.
- **Port 80 is already in use.** The nginx package from Stage 1 holds it. Your implementation must stop and disable it first, and your rollback must start it again.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
