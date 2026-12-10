#!/usr/bin/env python3
"""scope_guard.py: refuse to run a command against a target that isn't in scope, or outside the time window.

  python3 scope_guard.py scope.conf TARGET -- command args...
  python3 scope_guard.py scope.conf 127.0.0.1 -- curl -sS http://127.0.0.1:5001/

TARGET must be an IP address (resolve names yourself, on purpose). Every attempt, allowed or refused,
is appended to activity.log with a UTC timestamp and the operator's name.
"""
import datetime
import getpass
import ipaddress
import shlex
import subprocess
import sys


def load(path):
    allow, deny, window = [], [], None
    for line in open(path, encoding="utf-8"):
        parts = line.split("#")[0].split()
        if not parts:
            continue
        if parts[0] == "allow":
            allow.append(ipaddress.ip_network(parts[1]))
        elif parts[0] == "deny":
            deny.append(ipaddress.ip_network(parts[1]))
        elif parts[0] == "window":
            window = [datetime.datetime.fromisoformat(p) for p in parts[1:3]]
    return allow, deny, window


def main():
    if len(sys.argv) < 5 or sys.argv[3] != "--":
        sys.exit(__doc__)
    conf, target, cmd = sys.argv[1], sys.argv[2], sys.argv[4:]
    allow, deny, window = load(conf)
    now = datetime.datetime.now()
    try:
        ip = ipaddress.ip_address(target)
        if any(ip in n for n in deny):
            verdict = "REFUSED (explicitly out of scope)"
        elif not any(ip in n for n in allow):
            verdict = "REFUSED (not in scope)"
        elif window and not (window[0] <= now <= window[1]):
            verdict = f"REFUSED (outside window {window[0]:%Y-%m-%d %H:%M} to {window[1]:%Y-%m-%d %H:%M})"
        else:
            verdict = "ALLOWED"
    except ValueError:
        verdict = "REFUSED (target must be an IP address)"
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open("activity.log", "a", encoding="utf-8") as log:
        log.write(f"{stamp}  {getpass.getuser()}  {target}  {verdict}  {shlex.join(cmd)}\n")
    print(f"{verdict}: {target}")
    if verdict != "ALLOWED":
        return 3
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
