#!/usr/bin/env python3
"""playbook.py (LAB ONLY): a minimal SOAR-style response playbook for one account, as a stand-in for a SOAR product.
  python3 playbook.py contain USER --version v1|v2 --approve      v1: disable the account only
                                                                  v2: disable + network-isolate the account's processes (kept alive as evidence)
  python3 playbook.py release USER
Every step is written to out/case-USER.md. Nothing runs without --approve (a human decision)."""
import argparse, datetime as dt, os, pwd, subprocess as sp, sys, time
LAB_USERS = {"alice", "bob"}                       # guard: never touch real or service accounts
p = argparse.ArgumentParser(); p.add_argument("action", choices=["contain", "release"]); p.add_argument("user")
p.add_argument("--version", default="v2"); p.add_argument("--approve", action="store_true"); a = p.parse_args()
if a.user not in LAB_USERS: sys.exit(f"refusing: {a.user} is not a lab account")
case = open(f"out/case-{a.user}.md", "a")
def log(s): line = f"{dt.datetime.now().strftime('%H:%M:%S.%f')[:-3]}  {s}"; print(line); case.write(line + "\n"); case.flush()
def run(cmd, must=True):
    r = sp.run(cmd, shell=True, capture_output=True, text=True); out = (r.stdout + r.stderr).strip()
    if r.returncode and must:                       # first version ignored exit codes and reported success after a failed action
        log(f"FAILED (exit {r.returncode}): {out}"); log("playbook stopped: containment NOT in place"); sys.exit(1)
    return out
uid = pwd.getpwnam(a.user).pw_uid
if a.action == "release":
    log(f"release {a.user}: " + (run(f"usermod -e '' {a.user}") or "account re-enabled"))
    log("network: " + (run("nft delete table inet contain", must=False) or "isolation removed")); sys.exit()
# 1. enrich: who is this, and what is running as them right now (preserved before anything changes)
log(f"## contain {a.user} (playbook {a.version})")
log("groups: " + run(f"id -nG {a.user}"))
procs = run(f"ps -u {a.user} -o pid=,etime=,args=")
log(f"running processes: {len(procs.splitlines())}"); [log("  " + l.strip()) for l in procs.splitlines()]
# 2. approval gate
if not a.approve: log("waiting for approval: re-run with --approve"); sys.exit(2)
t0 = time.time(); log("approved")
# 3. actions
log("disable account: " + (run(f"usermod -e 1 {a.user}") or "expired (blocks new logins, including SSH keys)"))
if a.version == "v2":
    out = run(f"""nft -f - <<N
table inet contain {{
  chain out {{ type filter hook output priority -10; policy accept;
    meta skuid {uid} ip daddr != 127.0.0.0/8 log prefix "CONTAIN-{a.user} " level info drop
  }}
}}
N""")
    log("network-isolate processes of uid %d (loopback kept, so telemetry still flows): %s" % (uid, out or "ok"))
if a.version == "v2": log("in place: " + run("nft list chain inet contain out | grep -o 'skuid [0-9]* .* drop'"))
log(f"actions done in {time.time() - t0:.2f} s; verify separately")
