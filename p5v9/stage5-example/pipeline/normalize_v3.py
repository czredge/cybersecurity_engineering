"""normalize_v3.py: v2 plus two sources the Stage 5 package needed: auditd file reads (UC3) and kernel netfilter egress
denials (UC5). Kernel log lines carry only seconds since boot, so their @timestamp is the collector's observed time (tagged)."""
import re
import normalize as v1
import normalize_v2 as v2
from normalize_v2 import *          # noqa
MERGES_AUDITD = True
_orig_auditd = v1.p_auditd

def p_auditd(r, e):
    if not _orig_auditd(r, e): return False
    m = re.match(r"type=(\S+) msg=audit\(([\d.]+):(\d+)\): (.*)", r); kv = dict(re.findall(r'(\w+)=("[^"]*"|\S+)', m[4]))
    if m[1] == "SYSCALL" and kv.get("syscall") == "257":                              # openat: a file access, not a process start
        e.update({"event.category": ["file"], "event.type": ["access"]})
    if m[1] == "PATH" and "name" in kv: e["file.path"] = kv["name"].strip('"')
    return True
v1.p_auditd = p_auditd

NF = re.compile(r"\[\s*[\d.]+\] (\S+) .*?SRC=(\S+) DST=(\S+) .*?PROTO=(\w+)(?: SPT=(\d+) DPT=(\d+))?")
def p_netfilter(r, e):
    m = NF.search(r)
    if not m: return False
    e.update({"event.category": ["network"], "event.type": ["denied"], "event.action": m[1].lower(), "source.ip": m[2], "destination.ip": m[3],
              "network.transport": m[4].lower()})
    if m[6]: e.update({"source.port": int(m[5]), "destination.port": int(m[6])})
    return True                                                                          # no @timestamp: the line has only uptime

_orig_normalize = v1.normalize
def normalize(rec):
    if rec["source"] == "auditd.file": rec = dict(rec, source="auditd.exec"); e = _orig_normalize(rec); e["event.dataset"] = "auditd.file"; return e
    if rec["source"] == "kernel.netfilter":
        e = {"event.original": rec["raw"], "event.dataset": "kernel.netfilter", "host.name": rec["resource"].get("host.name")}
        try: ok = p_netfilter(rec["raw"], e)
        except Exception as x: ok = False; e["error.message"] = str(x)
        if not ok: e.setdefault("tags", []).append("_parse_failure")
        e["@timestamp"] = v1.from_ns(rec["observed_ns"]); e.setdefault("tags", []).append("timestamp_from_observed")
        return e
    return _orig_normalize(rec)
v2.normalize = normalize

def normalize_all(recs):
    out, seqs = [], {}
    for i, rec in enumerate(recs):
        e = normalize(rec); e["_from"] = [i]
        if e.get("event.dataset") in ("auditd.exec", "auditd.file") and "auditd.sequence" in e:
            key = (e["event.dataset"], e.get("host.name"), e["auditd.sequence"])
            if key in seqs:
                m = seqs[key]; m["_from"].append(i); m["event.original"] += "\n" + e["event.original"]
                for k, v in e.items():
                    if k not in ("event.original", "_from", "auditd.record_type"): m.setdefault(k, v)
                continue
            seqs[key] = e
        out.append(e)
    return out
