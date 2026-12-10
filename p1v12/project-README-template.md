# Stage 1 project: Build, Break, Restore

Copy this file into your project folder as `README.md`, and replace each section. Use fictional names and lab addresses only, and no passwords or keys.

## What's inside

| File | What it contains |
| --- | --- |
| `architecture.png` | VM, network, nginx, files on disk, and the path of a request |
| `build-notes.md` | Every command in order: what it does, and what you saw |
| `recovery-evidence.md` | Commands, output, and timings, from fault to verified fix |
| `troubleshooting.md` | Symptom, checks, cause, fix, and verification |

## The lab

Ubuntu Server 24.04 in VirtualBox, with nginx serving `http://lab-web`. Snapshot: `project-baseline`.

## The fault

- **What I broke, and when:** (fault, `date` output)
- **What I saw:** (symptom)

## The recovery

- **Method:** fix the cause / restore from `/backup` / roll back the snapshot
- **Why this method:**
- **Outage:** from (time) to (time), (minutes) minutes

## Verification

```
sudo nginx -t
systemctl is-active nginx
curl -I http://lab-web
sha256sum -c ~/site-hashes.txt
```

(paste the output)

## Risks, assumptions, and limits

(what could go wrong, what you assumed, and what this lab doesn't show)
