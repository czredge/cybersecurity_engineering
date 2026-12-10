# Hardening worksheet: Linux and Windows lab systems

**Lab only.** `harden_linux.sh before` deliberately weakens the VM (kernel settings, `/etc/shadow` permissions, an exposed Redis in a namespace). Use a disposable Ubuntu 24.04 VM, as root. For Windows, use a lab VM and take a snapshot first.

## Linux

```bash
sudo apt-get install -y nftables redis-server auditd lynis python3
sudo ./harden_linux.sh before
sudo ./check_linux.sh                 | tee my-before.txt     # expect 0 passed, 7 failed
sudo lynis audit system --quick       # optional second opinion (a hint, not a risk measure)
sudo ./harden_linux.sh harden
sudo ./check_linux.sh                 | tee my-after.txt      # expect 7 passed
sudo python3 drift.py baseline
sudo ./drift_simulate.sh
sudo python3 drift.py check           | tee my-drift.txt      # expect 4 drifted
sudo ./harden_linux.sh harden && sudo python3 drift.py check  # expect 2 still drifted: why?
sudo ausearch -k ssh_config -i | tail                         # what did C7 record?
# investigate, fix properly, then:
sudo python3 drift.py check && sudo ./check_linux.sh
sudo ./harden_linux.sh down
```

Reference outputs from the video are in `outputs/`, including the first harden run (`after-first-run.txt`: 5/7, a real Redis restart race and a bug in the C7 check, both fixed in these scripts).

## Windows (not run in the video)

```powershell
# elevated PowerShell on a Windows 10/11 or Server 2022 lab VM, after a snapshot
.\check-windows.ps1      # before
.\harden-windows.ps1 -WhatIf   # see what would change
.\harden-windows.ps1
.\check-windows.ps1      # after
```

The ASR rules start in **AuditMode**. Review the events (Microsoft-Windows-Windows Defender/Operational, event ID 1122 for audited ASR blocks) before switching to Enabled. Check the IDs and action values in Microsoft's "Attack surface reduction rules reference" for your Windows version.

## For each control

| Control | What it does | Benchmark item it relates to (CIS or vendor guide) | Operational implication | Exception you'd justify? |
|---|---|---|---|---|
| C1 SSH | | | | |
| C2 host firewall | | | | |
| C3 Redis exposure | | | | |
| C4 patching | | | | |
| C5 kernel settings | | | | |
| C6 permissions | | | | |
| C7 audit rules | | | | |
| W1–W7 | | | | |

## Questions

1. The first harden run said "applied", but C3 failed. What would have happened if you had only checked that the script exited 0?
2. Why did C2 still pass after the firewall drift? Which tool saw it, and why?
3. Re-running harden didn't remove `10-debug.conf`. Change the scripts so this can't happen silently. Which option did you choose, and what's its downside?
4. EPP or EDR: which of W1–W7 prevent, and which produce evidence for detection?
5. What can an attacker with root/admin still do to these controls (T1685), and what would you need in Stage 5 to notice?
