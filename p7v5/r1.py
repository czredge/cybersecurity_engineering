#!/usr/bin/env python3
"""r1.py EVENTS.jsonl: DET-001 rule R1 v2 (P7-V5; v1 = P7-V4 rules.py R1, kept as r1_v1.py): one alert per process that changed a cron location,
minus the package manager and changes matching an approved change record (path + time window)."""
import csv, json, sys, datetime as dt
P = lambda s: dt.datetime.fromisoformat(s)
CRON = ("/etc/crontab", "/etc/cron.d/", "/etc/cron.hourly/", "/etc/cron.daily/", "/etc/cron.weekly/", "/etc/cron.monthly/", "/var/spool/cron/")
# v2 (after SIM-2026-011 run 2): + renameat/renameat2 (mv), link/linkat (hard link), symlink/symlinkat, fchmodat, fchownat.
# v1 listed only the syscalls the P7-V1/P7-V4 procedures happened to use, so mv, ln and ln -s into /etc/cron.d were missed.
WRITES = {"openat", "open", "creat", "rename", "renameat", "renameat2", "link", "linkat", "symlink", "symlinkat",
          "chown", "fchown", "fchownat", "lchown", "chmod", "fchmod", "fchmodat", "unlink", "unlinkat", "setxattr", "fsetxattr", "truncate", "ftruncate"}
def detect(path, chg_file="change_records.csv"):
    chg = list(csv.DictReader(open(chg_file))); groups = {}; out = []
    for e in map(json.loads, open(path)):
        p = e["file.path"] or ""
        if e["event.action"] not in WRITES or not p.startswith(CRON) or p.endswith("/"): continue
        groups.setdefault(e["process.pid"], []).append(e)
    for pid, es in groups.items():
        if es[0]["process.executable"] == "/usr/bin/dpkg": continue
        t = P(es[0]["@timestamp"])
        renames = [e["file.path"] for e in es if e["event.action"].startswith("rename")]
        final = sorted(set(renames)) if renames else sorted({e["file.path"] for e in es})
        if all(any(f == c["path"] and P(c["start"]) <= t <= P(c["end"]) for c in chg) for f in final): continue
        out.append(dict(rule="R1 cron change", time=t.isoformat(timespec="seconds"), user=es[0]["user.id"], process=es[0]["process.executable"], paths=";".join(final), events=len(es)))
    return out
if __name__ == "__main__":
    a = detect(sys.argv[1]); json.dump(a, open(sys.argv[2] if len(sys.argv) > 2 else "out/r1-alerts.json", "w"), indent=1)
    for x in a: print(" · ".join(f"{k}={v}" for k, v in x.items()))
    print(len(a), "alerts")
