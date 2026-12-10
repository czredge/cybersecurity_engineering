#!/usr/bin/env python3
"""access_review.py: a quick access review for a small Linux server (run as root).
For each account: can it log in, how, what sudo gives it, and how old its credentials are.
Usage: sudo python3 access_review.py user1 user2 ..."""
import sys, pwd, grp, subprocess, os, re, datetime as dt

def sh(*a): return subprocess.run(a, capture_output=True, text=True).stdout
today = dt.date.today()
print(f"{'account':<12} {'SSH login':<20} {'password':<9} {'groups':<20} {'sudo':<30} {'SSH keys':<16} MFA")
for u in sys.argv[1:]:
    try: p = pwd.getpwnam(u)
    except KeyError: print(f"{u:<12} (no such account)"); continue
    sp = sh("passwd", "-S", u).split(); pw = {"P": "set", "L": "locked", "NP": "EMPTY"}.get(sp[1] if len(sp) > 1 else "?", "?")
    exp = re.search(r"Account expires\s*:\s*(.*)", sh("chage", "-l", u)); exp = exp.group(1).strip() if exp else "?"
    expired = exp not in ("never", "?") and dt.datetime.strptime(exp, "%b %d, %Y").date() <= today
    nologin = p.pw_shell.endswith(("nologin", "false"))
    login = "no (expired)" if expired else "no (nologin shell)" if nologin else "yes"
    groups = ",".join(g.gr_name for g in grp.getgrall() if u in g.gr_mem) or "-"
    sl = sh("sudo", "-n", "-l", "-U", u)
    rules = sl.split("may run the following commands", 1)[1] if "may run the following" in sl else ""
    if re.search(r"NOPASSWD: ALL\s*$", rules, re.M): sudo = "ALL (no password)"
    elif rules: sudo = "only: " + ", ".join(sorted({os.path.basename(c) for c in re.findall(r"(/usr/bin/\S+)", rules)}))
    else: sudo = "none"
    keys = []
    ak = os.path.join(p.pw_dir, ".ssh", "authorized_keys")
    if os.path.exists(ak):
        keys = ["restricted" if re.match(r"^(restrict|command=|from=)", l.strip()) else "unrestricted" for l in open(ak) if l.strip() and not l.startswith("#")]
    keysum = f"{len(keys)} {'/'.join(sorted(set(keys)))}" if keys else "none"
    mfa = "TOTP" if os.path.exists(os.path.join(p.pw_dir, ".google_authenticator")) else "-"
    print(f"{u:<12} {login:<20} {pw:<9} {groups[:20]:<20} {sudo[:30]:<30} {keysum:<16} {mfa}")
