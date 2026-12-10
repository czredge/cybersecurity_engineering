#!/usr/bin/env python3
"""drift.py: record the effective security state, then report anything that changed (LAB ONLY, root).
  sudo python3 drift.py baseline   # after hardening and checking: save baseline.json
  sudo python3 drift.py check      # compare now with the baseline; exit 1 on drift"""
import json, subprocess, sys, os, hashlib

def sh(cmd): return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()
def state():
    s = {}
    t = sh("/usr/sbin/sshd -T")
    for k in ("permitrootlogin", "passwordauthentication", "maxauthtries", "x11forwarding"):
        s[f"sshd.{k}"] = next((l.split(" ", 1)[1] for l in t.splitlines() if l.startswith(k + " ")), "?")
    s["sshd.drop-ins"] = " ".join(sorted(os.listdir("/etc/ssh/sshd_config.d")))
    for k in ("kernel.kptr_restrict", "kernel.dmesg_restrict", "fs.protected_symlinks", "fs.protected_hardlinks", "net.ipv4.conf.all.send_redirects"):
        s[f"sysctl.{k}"] = sh(f"sysctl -n {k}")
    for f in ("/etc/shadow", "/etc/examplevet-app.conf", "/etc/sudoers"):
        s[f"perm.{f}"] = sh(f"stat -c '%a %U:%G' {f}")
    rules = [l.strip() for l in sh("ip netns exec srv nft list ruleset").splitlines() if "dport" in l or "saddr" in l or "policy" in l]
    s["firewall.rules"] = rules
    s["listen.srv"] = sorted(l.split()[3] for l in sh("ip netns exec srv ss -ltnH").splitlines())
    s["apt.unattended"] = sh("apt-config dump APT::Periodic::Unattended-Upgrade")
    s["audit.rules"] = hashlib.sha256(sh("auditctl -l").encode()).hexdigest()[:12]
    return s

if len(sys.argv) < 2 or sys.argv[1] not in ("baseline", "check"): sys.exit(__doc__)
if sys.argv[1] == "baseline":
    json.dump(state(), open("baseline.json", "w"), indent=1); print(f"baseline saved: {len(state())} settings"); sys.exit(0)
base, now, drift = json.load(open("baseline.json")), state(), 0
for k in base:
    if base[k] != now.get(k):
        drift += 1
        if isinstance(base[k], list):
            for x in sorted(set(now[k]) - set(base[k])): print(f"DRIFT  {k}: added   {x}")
            for x in sorted(set(base[k]) - set(now[k])): print(f"DRIFT  {k}: removed {x}")
        else:
            print(f"DRIFT  {k}: {base[k]}  →  {now.get(k)}")
print(f"\n{len(base)} settings checked, {drift} drifted")
sys.exit(1 if drift else 0)
