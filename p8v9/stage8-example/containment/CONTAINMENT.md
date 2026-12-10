# INC-0043 containment: options, choice, tests

Approved by the incident lead (P8-V3 escalation, 00:45Z). Run: `contain.sh`, 2026-11-05 00:52–00:53Z. Real output: `out/containment-log.txt`, `out/tests.txt`.

Each test states a **requirement**: the attacker must be blocked, and the clinic's admin and services must keep working. A FAIL means that requirement isn't met.

| Option | Threat addressed | Operational impact | Tested result | Decision |
|---|---|---|---|---|
| C0 isolate vetsrv01 | all access | **high**: blocks the clinic's own admin; in production also the file share and scheduling | attacker BLOCKED · legitimate admin **BLOCKED** (FAIL) | **rejected** (disproportionate when targeted controls work) |
| C1 block 127.0.0.77 → sshd | attacker's address | low | attacker from .77 BLOCKED · **same key from .78 ALLOWED** (FAIL) | kept, but not enough on its own |
| C2 replace the compromised admin key | the stolen SSH key, from any address | medium: the admin needs the new key | same key from .78 BLOCKED · admin with new key ALLOWED | **applied** |
| C3 sinkhole exfil.example | DNS exfiltration | low (queries still logged) | exfil.example → 0.0.0.0 · booking.examplevet.example still resolves | **applied** |
| C4 restart cloud trail | cloud blindness | none | trail logging True | **applied** |
| C4b deactivate cloud key | the stolen cloud key | low | **not testable**: the emulator doesn't check keys | to do in real IAM (A1) |

**Reversibility:** every applied control has a written rollback.
- Rolling back C2 reopened access from .78, as expected. Re-applying it blocked access again.
- After rolling back C1, the attacker stayed blocked, because C2 was still on. Removing the rule was checked in the nft ruleset, not by an access test.
- C3's rollback is written but wasn't run.

**Evidence:**
- The P8-V3 register still verified before and after (`all evidence matches the register`).
- The state that containment changed was saved and hashed in `out/pre/` first (authorized_keys, the vetadmin crontab, dnsmasq.conf, the nft ruleset).
- The removed key line is kept in `quarantine/`.

**Not done here:** the beacon line (eradication, P8-V5). Cloud activity between 21:00:13Z and 00:53:05Z stays unknown.
