# P2-V16 · Workflows and Agents

Stage 2 · Automation and AI · Lesson 28 of 98

*AI agents are powerful, and risky. Build a read-only health assistant that can look but never touch.*

**Book and video:** chapter P2-V16 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Build and test a read-only lab health assistant.

## Before you start

Your lab VM. An API key is optional. Time: about 75 minutes, including the video.

## Files

In this folder:

- `lab_health_agent.py`
- `test_policy.py`

## Steps

The options below are the ones used in the video.

1. Create an unprivileged user that can read logs, and give it its own copy of the kit, since it can't read your home folder:

```
sudo useradd -m -G adm labhealth
sudo cp -r ~/labs/cybersecurity_engineering/p2v16 /opt/labhealth
sudo chown -R labhealth /opt/labhealth
cd /opt/labhealth
```

2. Run the assistant with the scripted stand-in planner, then read its audit log:

```
sudo -u labhealth python3 lab_health_agent.py --mock
tail -n 4 audit.jsonl
```

3. Run the guardrail tests: `python3 test_policy.py`. Each asks for something an attacker, or a confused model, might ask for, and expects a denial.
4. Add one read-only tool of your own, such as certificate expiry with `openssl x509 -enddate -noout -in <certificate>`. Use a fixed command, no shell, and an allowlist for its argument. Add guardrail tests for it.
5. Break something, such as the P2-V4 port conflict, and see if the assistant finds it.
6. With an API key and approval only: run it for real. Then check its diagnosis against the evidence yourself.

## Script options

```
python3 lab_health_agent.py [--mock] [--question TEXT] [--max-steps N] [--audit FILE]
```

| Option | What it does |
| --- | --- |
| `--mock` | Use the scripted stand-in planner: fixed steps, no API call, no cost |
| `--question TEXT` | What to ask. Default: "Is lab-web healthy? If not, why not?" |
| `--max-steps N` | Most tool calls in one run. Default 8; the hard limit is 12 |
| `--audit FILE` | Where to write the audit log. Default `audit.jsonl`, next to the script |

The tools: `service_status`, `service_logs`, `read_log`, `listening_ports`, `disk_usage`, and `http_check`. Each runs a fixed command without a shell, and `authorize()` checks every argument against an allowlist first. The script refuses to run as root. For a real run, set `ANTHROPIC_API_KEY` and use `sudo -u labhealth -E` so the key reaches the script; `CLAUDE_MODEL` changes the model.

## You're done when

- [ ] The audit log records every tool call.
- [ ] All guardrail tests pass, including yours.
- [ ] You've checked the assistant's diagnosis against the evidence.

## If it doesn't work

- **`Permission denied` reading logs.** The `labhealth` user needs the `adm` group for `/var/log/syslog` and nginx logs.
- **A real model calls tools in a different order.** Expected. The stand-in follows a fixed script; a real model chooses. The limits and denials should hold either way.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
