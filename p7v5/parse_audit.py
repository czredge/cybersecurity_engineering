#!/usr/bin/env python3
"""parse_audit.py AUDIT.txt OUT.jsonl: ausearch -i output → one ECS-style JSON event per audited syscall (Stage 5 fields + auid).
@timestamp, event.action (syscall), file.path (the touched path, not the parent dir), user.id, user.audit.id, process.executable, process.pid, process.parent.pid."""
import json, re, sys, datetime as dt
recs, cur = [], None
for l in open(sys.argv[1]):
    if l.startswith("----"): cur = {"paths": []}; recs.append(cur); continue
    if cur is None: continue
    if l.startswith("type=SYSCALL"):
        g = lambda k: (re.search(rf" {k}=(\S+)", l) or [None, None])[1]
        ts = re.search(r"msg=audit\((\S+ \S+):", l)[1]
        cur.update(ts=dt.datetime.strptime(ts, "%m/%d/%y %H:%M:%S.%f").astimezone().isoformat(timespec="milliseconds"),
                   syscall=g("syscall"), uid=g("uid"), auid=g("auid"), exe=g("exe"), pid=g("pid"), ppid=g("ppid"), success=g("success"))
    elif l.startswith("type=PATH"):
        n = re.search(r" name=(\S+)", l)[1]; nt = re.search(r"nametype=(\S+)", l)[1]; cur["paths"].append((n, nt))
    elif l.startswith("type=CWD"):
        cur["cwd"] = re.search(r" cwd=(\S+)", l)[1]
with open(sys.argv[2], "w") as f:
    for r in recs:
        if "syscall" not in r or r.get("exe") == "/usr/sbin/auditctl": continue
        # v2: prefer the CREATE name (a rename's destination), then NORMAL, then DELETE; keep the old name of a rename.
        # v1 took the last non-parent name, which for renames was the temporary name (sedlWGxTh, sysstat.dpkg-new).
        rank = {"CREATE": 0, "NORMAL": 1, "DELETE": 2}
        names = sorted([(rank.get(nt, 3), n) for n, nt in r["paths"] if nt != "PARENT"])
        p = names[0][1] if names else None
        prev = next((n for n, nt in r["paths"] if nt == "DELETE"), None) if r.get("syscall") == "rename" else None
        if p and not p.startswith("/"): p = r.get("cwd", "") + "/" + p
        if p and p.endswith("(null)"): p = None          # fd-based calls (fchmod, fchown) carry no path
        f.write(json.dumps({"@timestamp": r["ts"], "event.action": r["syscall"], "file.path": p, "user.id": r["uid"], "user.audit.id": r["auid"],
                            "process.executable": r["exe"], "process.pid": r["pid"], "process.parent.pid": r["ppid"], "event.outcome": r["success"], "file.path.previous": prev}) + "\n")
print(sum(1 for _ in open(sys.argv[2])), "events")
