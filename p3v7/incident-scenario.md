# Incident scenario: ransomware at ExampleVet (tabletop)

Fictional. Use it for a 30-minute tabletop exercise, or as a model for your own scenario.

## Timeline

| Time (Monday) | What happens | Questions for the table |
|---|---|---|
| 08:52 | A front-desk PC opens an "invoice" attachment from an unknown sender. | What could have stopped this? Who would know it happened? |
| 09:10 | Files on the shared drive turn into `.age` copies; `READ_ME.txt` appears. | Who notices first: a person, or a tool? |
| 09:14 | `detect_mass_change.sh` alerts: "isolate the host, then call the incident lead". | Who is the incident lead? How do they hear about it? |
| 09:20 | The front desk can't open client records. Phones start ringing. | What do staff tell clients? Who decides? |
| 09:30 | Is the PC still connected? Are other machines affected? | Who isolates it, and how (cable, Wi-Fi, switch port)? Has anyone practiced? |
| 10:00 | Do the attackers have a copy of client data? | Who decides whether to notify clients or a regulator, and with what legal advice? Insurer? |
| 10:30 | Restore from last night's backup. | Are the backups intact? Who restores, how long does it take at real size, and how do you verify it? |
| Next week | Lessons learned. | What changes in the risk register, threat model and control map? Who owns each action? |

## Control map

Fill in `controls.csv` (function, control, owner, status, evidence), then run:

```bash
python3 lifecycle_map.py controls.csv
```

Status: **tested** (with evidence), **untested** (exists but never checked), **missing**. A control counts as covered only with an owner and tested evidence.

## Lab: detection and recovery (lab VM only)

```bash
sudo apt install age bc
./setup_lab7.sh                                            # fictional files + backup + manifest
./detect_mass_change.sh /srv/examplevet/lab7/share 5 20   # baseline
./simulate_ransomware.sh                                   # refuses to run anywhere except /srv/examplevet/lab7/share
./detect_mass_change.sh /srv/examplevet/lab7/share 5 20   # alert
./restore_and_verify.sh                                    # restore to a new folder, verify every file
```

Real output from production:

```text
files changed in the last 5 min: 0   *.age files: 0   ransom notes: 0
OK
files changed in the last 5 min: 37   *.age files: 36   ransom notes: 1
ALERT  possible ransomware in /srv/examplevet/lab7/share: isolate the host, then call the incident lead
restored to /srv/examplevet/lab7/restore-LpjM/share: 36 files, verification OK, 0.01 s
```

## Gaps from the ExampleVet map

```text
NO OWNER   Govern    Incident roles: who leads; who decides; who talks to clients
MISSING    Protect   MFA on email and remote access
MISSING    Detect    Logs copied off the server
MISSING    Recover   Backups the server can't delete (separate credentials; object lock)
UNTESTED   Respond   Isolate an infected PC
UNTESTED   Respond   Decide on notifying clients or regulator
```
