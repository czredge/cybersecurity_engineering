#!/usr/bin/env python3
"""evidence.py: which evidence did each procedure leave? Matches auditd events (by time) to the procedure steps in out/steps.txt,
and compares the cron-location hashes before and after."""
import re
steps = [(l.split()[0], l.split(" ", 1)[1].strip()) for l in open("out/steps.txt") if re.match(r"\d\d:\d\d:\d\d P\d", l)]
def events(f):
    out = []
    for l in open(f):
        if not l.startswith("type=SYSCALL"): continue
        g = lambda k: (re.search(rf" {k}=(\S+)", l) or [None, "-"])[1]
        out.append(dict(t=re.search(r"\d\d:\d\d:\d\d", l)[0], syscall=g("syscall"), uid=g("uid"), auid=g("auid"), comm=g("comm")))
    return out
files, execs = events("out/audit-cron_file.txt"), events("out/audit-crontab_exec.txt")
paths = {}
for l in open("out/audit-cron_file.txt"):
    if l.startswith("type=PATH") and "nametype=PARENT" not in l:
        t = re.search(r"\d\d:\d\d:\d\d", l)[0]; n = re.search(r" name=(\S+)", l)[1]; paths.setdefault(t, set()).add(n)
before = dict(reversed(l.split()) for l in open("out/hashes-before.txt")); after = dict(reversed(l.split()) for l in open("out/hashes-after.txt"))
changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
W = [44, 26, 30, 22, 26]
print("  ".join(h.ljust(w) for h, w in zip(["procedure", "crontab executed (auditd)", "cron file written (auditd)", "who (uid · auid)", "hash changed"], W)))
for t, name in steps:
    ex = [e for e in execs if e["t"] == t and e["syscall"] == "execve"]
    fw = [e for e in files if e["t"] == t and e["comm"] != "auditctl"]
    who = f"{fw[0]['uid']} · {fw[0]['auid']}" if fw else "-"
    p = sorted(paths.get(t, []))
    hit = [c for c in changed if any(c.endswith(x.split("/")[-1]) or x in c for x in p)] or ["?"]
    print("  ".join(str(v)[:w].ljust(w) for v, w in zip([f"{name}", "yes" if ex else "no", f"yes · {fw[0]['comm']} {'/'.join(sorted({e['syscall'] for e in fw}))}" if fw else "no", who, hit[0].replace('/var/spool/cron/crontabs/', 'spool/')], W)))
print(f"\nhash changes (before → after): {len(changed)} files: " + ", ".join(changed))
print("cron daemon running during the test:", "no (container: the jobs were installed but never ran)")
