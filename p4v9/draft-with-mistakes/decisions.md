# Decision log (top five)

## D1 Restore testing before offsite backups
**Chose:** a monthly restore test and a drill now; offsite append-only copy next quarter. **Alternatives:** offsite first; both at once. **Why:** an untested backup was the bigger unknown, and the drill found two real faults (missing folder, lost ACLs). **What would change my mind:** any sign of an attacker with root on the server: then offsite moves to this week.

## D2 TOTP for admins, not hardware keys
**Chose:** TOTP on the bastion. **Alternatives:** FIDO2 keys; SSH certificates. **Why:** two admins, no budget line this quarter, TOTP works with the existing PAM setup. **What would change my mind:** a phishing attempt aimed at the contractor, or a third admin: then hardware keys.

## D3 Accept the public website bucket (X1)
**Chose:** a documented exception, reviewed 2027-05-01. **Alternatives:** move the site to a CDN with a private origin. **Why:** it holds only public assets; the cloud review flags anything new in it. **What would change my mind:** any non-site object appearing there.

## D4 No automatic reboots (X2)
**Chose:** a monthly reboot window. **Alternatives:** automatic reboot at 03:00. **Why:** the clinic takes emergency calls overnight, and the booking app is single-instance. **What would change my mind:** a kernel vulnerability being actively exploited: then reboot the same day.

## D5 Fix the reminders client in code, not just by upgrading
**Chose:** refuse redirects with credentials attached, plus the upgrades. **Alternatives:** upgrade only (scanner clean). **Why:** the upgrade-only control run still leaked the API key (VULN-2026-014). **What would change my mind:** the partner requiring redirects: then an allow-list of their hosts.
