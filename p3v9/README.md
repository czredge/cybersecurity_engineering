# P3-V9 · MITRE ATT&CK Fundamentals

Stage 3 · Security Foundations · Lesson 40 of 98

*MITRE ATT&CK is the shared language of defenders. Learn tactics, techniques and procedures by mapping a real scenario.*

**Book and video:** chapter P3-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Map a simple attack scenario to ATT&CK tactics and techniques, and check the mapping.

## Before you start

Your lab VM, and the ATT&CK data file (the kit's README shows how to download it). Time: about 60 minutes, including the video.

## Files

In this folder:

- `attack_map.py`
- `mapping-draft.csv`
- `mapping.csv`

## Steps

The options below are the ones used in the video.

1. Download the Enterprise ATT&CK STIX data as the README describes. It's about 55 MB, so it isn't in the kit.
2. Choose a scenario: the video's ransomware attack, the stolen contractor password, or the booking app flaw from P3-V6.
3. Write five to eight steps as procedures: what exactly happened.
4. Map each step to a technique and tactic, and label the evidence: **observed**, **assumed**, or **unknown**.
5. Check it: `python3 attack_map.py mapping.csv`. Fix what it flags, such as revoked IDs or a technique under the wrong tactic.
6. Record the ATT&CK version, and write one sentence: which step would you most want to detect, and why?

## About this kit

### Get the data (once, about 55 MB)

```bash
mkdir -p data
curl -L -o data/enterprise-attack.json \
  https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json
```

The video used **Enterprise ATT&CK v20.0 (2026-10-13)**. `attack_map.py` prints the version it loaded; write it in your mapping. To pin a version, download the versioned file from the same repository (for example `enterprise-attack/enterprise-attack-20.0.json`) instead.

### Check a mapping

```bash
python3 attack_map.py mapping-draft.csv   # 3 problems, exit code 1
python3 attack_map.py mapping.csv         # 8 mapped, 0 problems
```

It flags IDs that don't exist (UNKNOWN), IDs that were replaced (REVOKED, with the replacement), and a tactic the technique isn't under (TACTIC). It doesn't judge whether the technique fits your procedure. That's your job.

### CSV columns

| column | meaning |
|---|---|
| step | order in the scenario |
| procedure | what happened, in plain words, specific to this attack |
| technique | ATT&CK ID, e.g. T1566.001 |
| tactic | the tactic name it serves in this step, e.g. Initial Access |
| evidence | `observed` (we have logs or artifacts), `assumed` (likely, not seen), `unknown` (we couldn't tell) |

### Your task

1. Pick a scenario (below) or use the ransomware one in `mapping.csv`.
2. Write 5–8 steps as procedures first, before looking up any IDs.
3. Find a technique and tactic for each step on attack.mitre.org.
4. Mark the evidence honestly.
5. Run `attack_map.py`, fix what it flags, and record the version.
6. One sentence: which step would you most want to detect, and why?

### Scenarios

- **Ransomware Monday (P3-V7):** the one in the video.
- **Stolen contractor password:** the IT contractor's password is reused from a breached site; someone logs in over the clinic VPN at 03:00, adds a new admin account, copies the client database and leaves.
- **Booking app flaw (P3-V6):** someone finds the booking app's predictable appointment IDs, scripts requests to read other clients' appointments, and posts some of them online.

### Remember

A mapping documents a relationship. It doesn't prove a detection works, and a technique "mapped" isn't a technique covered. Use fictional or lab data only.

## You're done when

- [ ] Every step has a technique, a tactic, and an evidence label.
- [ ] The checker reports no problems, and the version is recorded.

## If it doesn't work

- **A technique ID is reported as revoked.** Look up its replacement in the data, and update the mapping.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
