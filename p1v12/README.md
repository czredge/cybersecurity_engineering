# P1-V12 · Stage 1 Project: Build, Break, Restore

Stage 1 · Systems Foundations · Lesson 12 of 98

*Your first portfolio project: build a lab, break it on purpose, and restore it, with the diagrams and evidence an employer wants to see.*

**Book and video:** chapter P1-V12 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Build a small lab, install an application, document its dependencies, introduce a controlled failure, and restore normal operation.

## Before you start

Your lab VM from P1-V4, and your notes from P1-V5, P1-V7, and P1-V8. Time: about 4 to 6 hours.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

**Build** (on the P1-V4 lab, Ubuntu Server 24.04 with nginx)

```
sudo mkdir -p /backup
echo "127.0.0.1 lab-web" | sudo tee -a /etc/hosts
echo "<h1>lab-web: Stage 1 project</h1>" | sudo tee /var/www/html/index.html
sudo groupadd webteam
sudo chgrp -R webteam /var/www/html && sudo chmod -R g+w /var/www/html
sudo tar -czf /backup/site.tar.gz -C /var/www html
sha256sum /var/www/html/* | tee ~/site-hashes.txt
curl -I http://lab-web          # HTTP/1.1 200 OK
```

Then power off and take a snapshot called `project-baseline`.

**Break and restore**

1. Write down the fault you'll introduce, and when: `date`.
2. Introduce it, then troubleshoot up the P1-V7 ladder, recording each check.
3. Restore by fixing the cause, restoring from `/backup`, or rolling back the snapshot. Note which you chose, and why.
4. Verify: `sudo nginx -t`, `systemctl is-active nginx`, a 200 from `curl -I http://lab-web`, and `sha256sum -c ~/site-hashes.txt`. Run `date` again to time the outage.

**Deliverables**

| Deliverable | What it contains |
| --- | --- |
| Architecture diagram | VM, network, nginx, files on disk, and the path of a request |
| Build notes | Every command in order: what it does, and what you saw |
| Recovery evidence | Commands, output, and timings, from fault to verified fix |
| Troubleshooting explanation | Symptom, checks, cause, fix, and verification |

Put everything in one folder, with a `README.md` that explains what's inside. Use fictional names and lab addresses only, and no passwords or keys.

**Rubric:** score each question 0 (missing), 1 (partial), or 2 (complete), for a total out of 12.

| Question | 2 points means |
| --- | --- |
| Understanding | You explain the system and every choice you made |
| Implementation | Everything in the brief is built |
| Verification | Every claim has evidence: output, hashes, timings |
| Troubleshooting | Checks follow the ladder, in order, with results |
| Communication | A classmate could rebuild your lab from your notes alone |
| Judgment | Risks, assumptions, and limits are stated |

## You're done when

- [ ] All four deliverables are in one folder, with a README.
- [ ] Your recovery is verified with hashes and timed.
- [ ] You've scored yourself against the rubric, and fixed anything below 2.

## If it doesn't work

- **`tar` says it can't open the archive.** Check that `/backup` exists and that you used `sudo`.
- **`groupadd: group 'webteam' already exists`.** You kept it from P1-V8. That's fine; carry on with the next line.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
