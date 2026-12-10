#!/usr/bin/env python3
"""sweep.py SINCE_UTC: persistence sweep on the lab host. Lists persistence locations for EVERY local user and the system
(cron, authorized_keys, shell start-up files, systemd units, sudoers, preload, profile.d), and every file there changed since
SINCE_UTC. Each change is classified against known facts: the incident timeline, recorded containment changes, the container's
boot time (platform rewrites), or UNEXPLAINED."""
import datetime as dt, glob, os, pwd, sys, json
since = dt.datetime.fromisoformat(sys.argv[1].replace("Z", "+00:00"))
boot = dt.datetime.fromtimestamp(dt.datetime.now().timestamp() - float(open("/proc/uptime").read().split()[0]), dt.timezone.utc)
KNOWN = json.load(open("known-changes.json"))          # {path: reason} from INC-0043 timeline + containment log
paths = ["/etc/crontab", "/etc/cron.d/*", "/etc/cron.hourly/*", "/etc/cron.daily/*", "/etc/cron.weekly/*", "/etc/cron.monthly/*",
         "/var/spool/cron/crontabs/*", "/etc/systemd/system/**", "/usr/lib/systemd/system/*.timer", "/etc/sudoers", "/etc/sudoers.d/*",
         "/etc/ld.so.preload", "/etc/profile", "/etc/profile.d/*", "/etc/bash.bashrc", "/etc/hosts", "/etc/resolv.conf", "/etc/hostname", "/etc/passwd", "/etc/shadow", "/etc/group"]
for u in pwd.getpwall():
    if u.pw_dir.startswith("/home/") or u.pw_dir == "/root":
        for f in (".ssh/authorized_keys", ".ssh/authorized_keys2", ".bashrc", ".profile", ".bash_profile", ".bash_logout", ".config/autostart/*", ".aws/credentials"):
            paths.append(os.path.join(u.pw_dir, f))
files = sorted({f for p in paths for f in glob.glob(p, recursive=True) if os.path.isfile(f)})
changed = []
for f in files:
    m = dt.datetime.fromtimestamp(os.path.getmtime(f), dt.timezone.utc)
    if m < since: continue
    if f in KNOWN: why = KNOWN[f]
    elif abs((m - boot).total_seconds()) < 120: why = f"platform: rewritten at container start ({boot:%H:%M:%S}Z)"
    else: why = "UNEXPLAINED"
    changed.append((m, f, why))
print(f"sweep since {since:%Y-%m-%dT%H:%M:%SZ} · {len(files)} persistence files checked across {len([u for u in pwd.getpwall() if u.pw_dir.startswith('/home/') or u.pw_dir == '/root'])} accounts · boot {boot:%H:%M:%S}Z")
for m, f, why in changed: print(f"  {m:%Y-%m-%dT%H:%M:%SZ}  {f:42} {why}")
print(f"{len(changed)} changed · {sum(1 for c in changed if c[2] == 'UNEXPLAINED')} unexplained")
# content check: mtimes can be reset (touch -d), so also search every persistence file for the incident's indicators
IOC = {"old admin SSH key": open("/home/student/labs/cybersecurity_engineering/p5v2/keys/admin.pub").read().split()[1], "stolen cloud key": "AKIDLABEXAMPLE0001",
       "exfil domain": "exfil.example", "attacker address": "127.0.0.77", "sim marker": "P8-V2-SIM"}
hits = [(f, k) for f in files for k, v in IOC.items() if v in open(f, errors="ignore").read()]
for f, k in hits: print(f"  IOC  {f:42} contains {k}")
print(f"{len(hits)} indicator hits in {len(files)} persistence files")
