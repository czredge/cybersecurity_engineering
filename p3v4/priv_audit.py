#!/usr/bin/env python3
"""priv_audit.py: compare who CAN do what on this Linux host with who SHOULD (access-policy.csv).

  sudo python3 priv_audit.py access-policy.csv

Read-only. Checks:
  - accounts with a login shell that aren't in the policy
  - departed users who can still log in
  - service accounts with a login shell
  - membership of root-equivalent groups (sudo, admin, wheel, docker, lxd, disk) not allowed by the policy
  - sudo rules broader than the policy allows (ALL, or NOPASSWD: ALL)
  - sudo rules for programs that open a pager or editor (journalctl, systemctl, less, vi ...) without --no-pager:
    from a root pager, "!sh" gives a root shell (see GTFOBins)
  - root cron jobs that run a file other users can write (a privilege-escalation path)
"""
import csv
import grp
import os
import pwd
import re
import stat
import subprocess
import sys

ROOT_EQUIV = ["sudo", "admin", "wheel", "docker", "lxd", "disk"]
PAGERS = {"journalctl", "systemctl", "less", "more", "man", "vi", "vim", "nano", "git"}
NOLOGIN = ("/usr/sbin/nologin", "/sbin/nologin", "/bin/false", "/usr/bin/false", "/bin/sync")


def sudo_rules(user):
    out = subprocess.run(["sudo", "-l", "-U", user], capture_output=True, text=True).stdout
    return [ln.strip() for ln in out.split("may run the following commands", 1)[-1].splitlines()[1:] if ln.strip()] \
        if "may run the following commands" in out else []


def password_locked(user):
    out = subprocess.run(["passwd", "-S", user], capture_output=True, text=True).stdout.split()
    return len(out) > 1 and out[1] == "L"


def root_cron_targets():
    files = ["/etc/crontab"] + [os.path.join("/etc/cron.d", f) for f in sorted(os.listdir("/etc/cron.d"))]
    for path in files:
        try:
            lines = open(path, encoding="utf-8").read().splitlines()
        except OSError:
            continue
        for ln in lines:
            parts = ln.split()
            if len(parts) >= 7 and not ln.lstrip().startswith("#") and parts[5] == "root":
                for tok in parts[6:]:
                    if tok.startswith("/") and os.path.isfile(tok):
                        yield path, tok


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    policy = {r["user"]: r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))}
    findings = []

    def add(kind, msg, fix):
        findings.append((kind, msg, fix))

    for pw in pwd.getpwall():
        login = pw.pw_shell not in NOLOGIN
        p = policy.get(pw.pw_name)
        if login and pw.pw_uid != 0 and not p:
            add("UNKNOWN", f"{pw.pw_name} has a login shell ({pw.pw_shell}) but isn't in the access policy", "find the owner; lock or remove")
        if not p:
            continue
        if p["status"] == "departed" and login:
            how = "password locked, but SSH keys may still work" if password_locked(pw.pw_name) else "password not locked"
            keys = os.path.join(pw.pw_dir, ".ssh", "authorized_keys")
            if os.path.exists(keys):
                how += f"; {keys} exists"
            add("DEPARTED", f"{pw.pw_name} ({p['role']}) still has a login shell ({how})", f"usermod -L -e 1 -s /usr/sbin/nologin {pw.pw_name}")
        if p["status"] == "service" and login:
            add("SERVICE", f"{pw.pw_name} is a service account with a login shell ({pw.pw_shell})", f"usermod -s /usr/sbin/nologin {pw.pw_name}")

    for g in ROOT_EQUIV:
        try:
            members = grp.getgrnam(g).gr_mem
        except KeyError:
            continue
        for m in members:
            allowed = policy.get(m, {}).get("admin_groups", "").split(",")
            if g not in allowed:
                add("EXCESS", f"{m} is in '{g}' (root-equivalent)", f"gpasswd -d {m} {g}")

    for user, p in policy.items():
        try:
            pwd.getpwnam(user)
        except KeyError:
            continue
        for rule in sudo_rules(user):
            broad = re.search(r"\)\s*(NOPASSWD:\s*)?ALL$", rule)
            if broad and p["sudo"] != "ALL":
                add("SUDO", f"{user} ({p['role']}): {rule}", "replace with the specific commands the role needs")
            elif not broad:
                for cmd in re.split(r",\s*", re.sub(r"^\([^)]*\)\s*(NOPASSWD:\s*)?", "", rule)):
                    prog = os.path.basename(cmd.split()[0]) if cmd.split() else ""
                    args = cmd.split()[1:]
                    pages = prog in PAGERS and not (prog == "systemctl" and not set(args) & {"status", "cat", "show", "edit", "list-units", "list-unit-files"})
                    if pages and "--no-pager" not in cmd:
                        add("SHELL-ESCAPE", f"{user} may run '{cmd}' as root; it can open a pager", f"use '{cmd.split()[0]} --no-pager {' '.join(cmd.split()[1:])}' in sudoers")

    for src, target in root_cron_targets():
        st = os.stat(target)
        if st.st_mode & (stat.S_IWOTH | stat.S_IWGRP) or st.st_uid != 0:
            add("ESCALATION", f"root runs {target} ({stat.filemode(st.st_mode)}) from {src}", f"chown root:root {target}; chmod 755 {target}")

    for kind, msg, fix in findings:
        print(f"{kind:<13}{msg}\n{'':<13}fix: {fix}")
    print(f"{len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
