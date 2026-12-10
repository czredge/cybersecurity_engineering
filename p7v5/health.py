#!/usr/bin/env python3
"""health.py START END: R0 telemetry-health rule for DET-001. Reads the audit system's own records (ausearch) and reports when
the evidence R1 needs could not arrive: cron_file watch rules removed (CONFIG_CHANGE remove_rule) or auditd stopped (DAEMON_END
→ DAEMON_START). While a gap is open, "no R1 alert" means "unknown", not "nothing happened"."""
import re, subprocess, sys
start, end = sys.argv[1], sys.argv[2]
out = subprocess.run(["ausearch", "-i", "-m", "CONFIG_CHANGE,DAEMON_END,DAEMON_START", "--start", start, "--end", end],
                     capture_output=True, text=True).stdout
rules, down, gaps, ev = 7, None, [], []
for l in out.splitlines():
    m = re.match(r"type=(CONFIG_CHANGE|DAEMON_END|DAEMON_START) msg=audit\(\S+ (\S+):", l)
    if not m: continue
    typ, t = m[1], m[2][:8]
    if typ == "CONFIG_CHANGE" and "key=cron_file" in l:
        rules += 1 if "op=add_rule" in l else -1 if "op=remove_rule" in l else 0
        rules = max(0, min(7, rules))
    if typ == "DAEMON_END": ev.append((t, "auditd stopped")); down = down or t
    if typ == "DAEMON_START": ev.append((t, "auditd started"))
    if typ == "CONFIG_CHANGE" and rules < 7 and down is None: down = t; ev.append((t, f"cron_file rules removed ({rules}/7 left)"))
    if down and rules == 7 and typ in ("CONFIG_CHANGE", "DAEMON_START") and not (typ == "CONFIG_CHANGE" and "op=remove_rule" in l):
        if typ == "DAEMON_START" or "op=add_rule" in l:
            gaps.append((down, t)); ev.append((t, "telemetry restored")); down = None
for t, s in ev: print(f"{t}  {s}")
for a, b in gaps: print(f"R0 telemetry gap · DET-001 blind {a} → {b} · severity=high · re-run R1 for this window when evidence is recovered")
if down: print(f"R0 telemetry gap · DET-001 blind since {down} (still open) · severity=high")
print(f"\n{len(gaps) + bool(down)} gap(s) between {start} and {end}")
