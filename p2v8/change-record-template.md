# Change record

Copy this file for each change, and fill in every section. A classmate should be able to follow it exactly, including the rollback, without asking you a question. Each question they ask is a defect in the procedure.

| Field | Value |
| --- | --- |
| ID | CHG-YYYY-NNN |
| Title | |
| Author | |
| Reviewer | |
| Planned window | date, start and end time |
| Risk | low / medium / high, and why |
| Systems affected | |

## Why

What problem does this solve, and what happens if you don't make the change?

## Before you start

- Snapshot or backup taken, named: 
- Access needed: 
- Pre-checks, with the expected result:

## Implementation

Numbered steps. Each has the exact command and the expected result.

1. `command`  
   Expect: 

## Verification

The evidence that the change worked. Paste the real output when you run it.

| Check | Command | Expected | Actual |
| --- | --- | --- | --- |
| | | | |

## Rollback

Test it before the change. Numbered steps, each with a command and the expected result.

1. 

**Roll back if:** the conditions that trigger it, such as a failed verification or an outage longer than N minutes.

## Result

What happened, how long it took, and anything to fix in this procedure next time.

---

# Worked example: CHG-2026-001, move lab-web into its container

| Field | Value |
| --- | --- |
| ID | CHG-2026-001 |
| Title | Serve lab-web from the lab-web:1.0 container on port 80 |
| Author | (you) |
| Reviewer | (classmate) |
| Planned window | 30 minutes |
| Risk | Low: lab VM only, snapshot taken, rollback tested |
| Systems affected | lab-vm: nginx package, Docker container lab-web |

## Why

The site should run from a versioned image (P2-V4), so every deploy is the same image. Today the nginx package serves it on port 80, and the container runs on 8080 for testing.

## Before you start

- Snapshot taken, named `before-chg-2026-001`.
- Access needed: sudo on lab-vm, and membership of the `docker` group.
- Pre-checks:
  - `docker image ls lab-web` shows `lab-web 1.0`.
  - `curl -s -o /dev/null -w '%{http_code}\n' http://localhost` prints `200` (served by the nginx package).

## Implementation

1. Stop and disable the nginx package, so it frees port 80:  
   `sudo systemctl disable --now nginx`  
   Expect: `systemctl is-active nginx` prints `inactive`.
2. Remove the test container, if it's running:  
   `docker rm -f lab-web`  
   Expect: `lab-web`, or `No such container`. Both are fine.
3. Start the container on port 80, restarting automatically:  
   `docker run -d --name lab-web --restart unless-stopped -p 80:80 lab-web:1.0`  
   Expect: a container ID.

## Verification

| Check | Command | Expected | Actual |
| --- | --- | --- | --- |
| Site answers | `curl -s -o /dev/null -w '%{http_code}\n' http://localhost` | `200` | |
| Container serves it | `docker logs lab-web \| tail -1` | your curl request | |
| Port owner | `sudo ss -ltnp \| grep ':80 '` | `docker-proxy` | |
| Package stays off | `systemctl is-enabled nginx` | `disabled` | |

## Rollback

1. `docker rm -f lab-web`  
   Expect: `lab-web`.
2. `sudo systemctl enable --now nginx`  
   Expect: `systemctl is-active nginx` prints `active`.
3. `curl -s -o /dev/null -w '%{http_code}\n' http://localhost`  
   Expect: `200`.

**Roll back if:** any verification check fails, or the site is down for more than 5 minutes.

## Result

(Fill in after the change.)
