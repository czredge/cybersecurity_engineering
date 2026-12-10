# INC-0043: eradication and recovery (CHG-0108, 2026-11-05 01:09–01:10Z)

Run: `eradicate.sh`. Real output: `out/recovery-log.txt`, `out/verify.txt`, `out/sweep-before.txt`, `out/sweep-after.txt`.

## 1. Find all the persistence first (`sweep.py`)
- **Scope:** 121 persistence files across 16 accounts: cron (system and every user), authorized_keys, shell start-up files, systemd units, sudoers, preload, profile.d.
- **Method:** each file changed since 20:59:50Z is classified against known facts: the incident timeline, recorded containment changes, the container's boot time, or *unexplained*. Every file is also searched for the incident's indicators (old SSH key, stolen cloud key, exfil domain, attacker address, simulation marker), because modification times can be reset.
- **Before:** 7 changed (4 platform rewrites at the 01:07:55Z container start, 1 containment change, 2 incident files), 0 unexplained, **3 indicator hits** (the crontab beacon, the credentials file ×2).
- **After:** 5 changed, 0 unexplained, **0 indicator hits**.
- **Limits:** only the listed locations, plus modification times and known indicators. It doesn't catch replaced binaries, kernel modules or new indicators.

## 2. Containment still in place?
The container restarted at 01:07:55Z, and **the C1 nft address block was gone** (firewall rules don't survive a restart). C2 (key replacement) and C3 (sinkhole, a config file) survived. C1 was re-applied; making it persistent is A7.

## 3. Eradicate and rotate
- **Beacon:** vetadmin's crontab was saved to `quarantine/` (sha256 recorded), then removed with `crontab -r`.
- **Cloud key:** the credentials file was moved out of vetadmin's home into quarantine. A new key was issued to a dedicated IAM user, backup-svc, and stored root-only (`/etc/examplevet/backup-svc.key`, mode 600). Deactivating the old key **can't be tested** in the lab emulator.
- **SSH key:** rotated during containment (P8-V4 C2).

## 4. Restore
The cloud audit trail is logging again. The emulator lost its state at the restart, so it was rebuilt. **Whether the client export in the bucket was changed can't be checked**: the emulator has no state from before the restart.

## 5. Verify: 14/14 (`out/verify.txt`)
| | Check | Result |
|---|---|---|
| V1–V2 | the attacker's old SSH key from .77 and .78 | BLOCKED |
| V3 | the admin with the new key | ALLOWED |
| V4–V6 | the attacker's own steps: credentials file · beacon line · exfil.example | absent · 0 · 0.0.0.0 |
| V7–V8 | the booking system resolves; cloud trail logging | 10.40.20.5 · True |
| V9–V10 | new cloud key root-only; C1 in the ruleset | 600 · present |
| V11–V12 | sweep: indicator hits; unexplained changes | 0 · 0 |
| V13–V14 | DET-001 on our own `crontab -r`: with CHG-0108 / without it | 0 alerts / 1 alert |

V13–V14 show that the detection still works: our own change didn't page anyone *because* it had a change record.

## 6. After recovery
- C1 and C3 stay for 30 days, then are reviewed.
- The 30-day watch (A8) covers sshd `Failed publickey` lines with the old fingerprint (the verification attempts already show up there), DET-001, and exfil.example queries.
- **TTR** (alert raised → recovered and verified): 00:40:00Z → 01:09:53Z = **29 m 53 s**.
- INC-0043 is now *recovered* (case_check.py 14/14).
  - The first run scored 13/14: my investigator log entry for the eradication said 01:09:40Z, but the `crontab -r` audit records are at 01:09:47Z. Each action now has its own time.
