"""normalize_v2.py: v1 plus the fixes sample-based validation asked for.
- strip terminal colour codes before parsing (werkzeug)
- merge auditd records into one event per serial (SYSCALL + EXECVE + PROCTITLE)
- cloud: actions with spaces; trail changes = configuration/change, everything else = api
- sshd: two more known messages; anything else stays tagged _parse_failure (uncertain output is never guessed)"""
import re
import normalize as v1
from normalize import *            # noqa
MERGES_AUDITD = True
_orig_werkzeug, _orig_sshd = v1.p_werkzeug, v1.p_sshd    # keep the originals: the replacements below call them
ANSI = re.compile(r"\x1b\[[0-9;]*m")

def p_werkzeug(r, e): return _orig_werkzeug(ANSI.sub("", r), e)

def p_cloud(r, e):
    m = re.match(r"(.+) by (\S+)$", r)
    if not m: return False
    trail = m[1] in ("StopLogging", "StartLogging", "CreateTrail", "DeleteTrail", "UpdateTrail")
    e.update({"cloud.provider": "aws", "event.action": m[1], "event.category": ["configuration"] if trail else ["api"],
              "event.type": ["change"] if trail else ["info"]}); return True

def p_sshd(r, e):
    if _orig_sshd(r, e): return True
    m = re.match(r"Received disconnect from (\S+) port (\d+):\d+: (.*)", r)
    if m: e.update({"event.category": ["session"], "event.type": ["end"], "source.ip": m[1], "source.port": int(m[2]), "event.reason": m[3]}); return True
    m = re.match(r"Server listening on (\S+) port (\d+)", r)
    if m: e.update({"event.category": ["process"], "event.type": ["start"], "event.action": "sshd_listening", "server.ip": m[1], "server.port": int(m[2])}); return True
    return False

v1.p_werkzeug, v1.p_cloud, v1.p_sshd = p_werkzeug, p_cloud, p_sshd     # used by v1.normalize's dispatch

def normalize(rec): return v1.normalize(rec)

def normalize_all(recs):
    out, seqs = [], {}
    for i, rec in enumerate(recs):
        e = normalize(rec); e["_from"] = [i]
        if e.get("event.dataset") == "auditd.exec" and "auditd.sequence" in e:
            key = (e.get("host.name"), e["auditd.sequence"])
            if key in seqs:                                 # merge into the event already started for this serial
                m = seqs[key]; m["_from"].append(i); m["event.original"] += "\n" + e["event.original"]
                for k, v in e.items():
                    if k not in ("event.original", "_from", "auditd.record_type"): m.setdefault(k, v)
                continue
            seqs[key] = e
        out.append(e)
    return out
