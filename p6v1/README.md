# P6-V1 · Security Tool Roles

Stage 6 · Analytics Platforms · Lesson 64 of 98

*SIEM, EDR, SOAR: the alphabet soup explained. Learn what each security tool actually does and when you need it.*

**Book and video:** chapter P6-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Map tools to monitoring and response requirements, and test one response action.

## Before you start

Your Stage 4 and Stage 5 projects, and a disposable lab VM. Time: about 75 minutes, including the video.

## Files

In this folder:

- `map_tools.py`
- `mapping-worksheet.md`
- `out/` (21 files)
- `playbook.py`
- `requirements.csv`
- `respond-test.sh`
- `run.sh`
- `tools-v1.csv`
- `tools.csv`
- `vantage.py`

## Steps

The options below are the ones used in the video.

1. List your requirements from your Stage 4 and Stage 5 projects: the use cases to detect, and the response actions you need, such as containing an account within 15 minutes.
2. List your tools by role (SIEM, EPP, EDR, NDR, XDR, SOAR), marking each as in place or a candidate. The kit's `tools.csv` is the model.
3. Replay the test actions and see which vantage point catches each one, as the video does with `respond-test.sh`.
4. Test at least one response action with `playbook.py`, and verify it independently, for example with a packet capture that counts what still gets out.
5. Run `python3 map_tools.py`. Mark each coverage **tested**, **claimed**, or **partial**, with a note saying what's missing.
6. Name your gaps, and one primary tool and owner for each requirement.

## About this kit

Builds on the P5-V2 lab (`/home/student/labs/cybersecurity_engineering/p5v2`: `start.sh`, `tests.sh`, `stop.sh`); adjust the path `P=` in `run.sh`.
Run as root in a disposable VM or container. Lab accounts only (alice, bob, vetsvc, vetadmin); documentation and loopback addresses only.

| Step | Command | Output |
|---|---|---|
| 1. capture the test actions from four vantage points | `bash run.sh` | `out/audit.txt`, `out/capture.pcap/.txt`, `out/sshd.log`, `out/dns.log`, `out/cloud_recording.jsonl`, `out/egress-deny.txt` |
| 2. which vantage point saw what | `python3 vantage.py` | `out/vantage.txt` |
| 3. containment test, verified by packet capture | `bash respond-test.sh v1` / `v2` | `out/respond-*.txt`, `out/case-alice*.md`, `out/respond-v2-drops.txt`, `out/respond-v2-auditd.txt` |
| 4. map tools to requirements | `python3 map_tools.py [requirements.csv tools.csv]` | `out/map-v1.txt` (first version, no partial marker), `out/map-v2.txt` |

Real results (2026-11-03): endpoint 4/7, network 3/7, logs/API 3/7, firewall 1/7, any vantage 7/7. Playbook v1 (disable only): 6 beacons in 12 s. Playbook v2 run 1: a syntax error in the isolation rule, reported as "actions done"; 6 beacons. v2 fixed (stops on any failed step): 0 beacons after isolation.

Stand-ins: auditd for an EDR agent's view, tcpdump for an NDR sensor, playbook.py for SOAR, the Stage 5 pipeline for a SIEM, moto's request recorder for cloud audit. Products in `tools.csv` other than these are generic candidates; their capabilities are written as fictional datasheet claims.

## You're done when

- [ ] Every requirement has a primary tool, an owner, and a coverage label.
- [ ] At least one response action is verified by something other than the tool that did it.

## If it doesn't work

- **The playbook says it worked, but traffic continues.** Check each step's exit code. The video's playbook ignored a failed firewall rule.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
