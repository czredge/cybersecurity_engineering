# Residual risk, ATT&CK, and what Stage 5 must watch

## Risks after implementation
| Risk | Before → after | Why it isn't lower |
|---|---|---|
| R1 ransomware | 20 → 9 | backup repository on the same host; offsite append-only copy planned |
| R2 contractor compromise | 15 → 8 | a live admin session still has full rights |
| R3 export leak | 12 → 4 | decrypted copies on the manager's laptop are outside these controls |
| R4 session cache | 8 → 4 | the app itself can still read Redis |
| R5 outage | 9 → 6 | disk alert not yet built |
| R6 guest Wi-Fi | 6 → 3 | wireless config drift isn't checked automatically |
| R7 share exfiltration | 16 → 12 | the app account can read every record; egress allow-list includes the update mirror |
| R8 partner credential leak | 12 → 4 | key rotation pending with the partner |

## ATT&CK techniques
| Technique | Status after Stage 4 | Monitoring need (Stage 5) |
|---|---|---|
| T1078 Valid Accounts | harder (MFA for admins) | admin logins outside the bastion; logins by expired accounts |
| T1110 Brute Force | harder (no passwords over SSH) | repeated TOTP failures on the bastion |
| T1021.004 SSH | harder (bastion only) | SSH to servers from anything but the bastion |
| T1552 Unsecured Credentials | harder (Redis password; secrets out of git) | reads of the secrets files by unexpected processes |
| T1190 Exploit Public-Facing Application | harder (patched, parameterized) | web errors and new outbound connections from the app container |
| T1021.002 SMB/Windows Admin Shares | harder (segmented) | SMB from guest or server networks |
| T1048 Exfiltration Over Alternative Protocol | harder (egress allow-list) | denied egress from the server (the firewall already logs it) |
| T1039 Data from Network Shared Drive | harder (ACLs) | one account reading many folders in minutes |
| T1486 Data Encrypted for Impact | recoverable (tested restore) | mass file renames/writes on the share |
| T1490 Inhibit System Recovery | **unchanged** (repo on the same host) | any `restic forget`/`prune` or deletion in the repository outside the schedule |
| T1530 Data from Cloud Storage | harder (no public backups) | GetObject on the backup bucket by anything but the restore role |
| T1078.004 Cloud Accounts | harder (role, no long-lived key) | new access keys; CloudTrail changes (T1685.002) |
| T1611 Escape to Host | harder (no socket, no privileged) | containers started with privileged or host mounts |
| T1525 Implant Internal Image | harder (signed digests) | deploy refusals (exit 2 or 3) from deploy.sh |
| T1528 Steal Application Access Token | harder (no cross-origin redirects) | partner API use from unknown sources (ask the partner) |
| T1557 Adversary-in-the-Middle | harder (HTTPS, no redirects followed) | gateway redirect errors from reminders |
| T1685.002 Disable or Modify Cloud Logs | unchanged | CloudTrail stop/update/delete events |
