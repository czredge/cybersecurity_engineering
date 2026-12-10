"""normalize.py: map raw records from nine sources to ECS fields (v1: first draft, written by an AI assistant before testing).
Every output keeps event.original. A record that doesn't parse keeps its raw text and gets tags: ["_parse_failure"],
never a guessed value."""
import json, re, sys
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
LOCAL = ZoneInfo("America/New_York")                      # the servers' zone, for formats that don't state one
def z(dt): return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
def from_ns(ns): return z(datetime.fromtimestamp(ns / 1e9, timezone.utc))

def p_sshd(r, e):
    m = re.match(r"Accepted (\S+) for (\S+) from (\S+) port (\d+)", r)
    if m:
        e.update({"event.category": ["authentication"], "event.type": ["start"], "event.outcome": "success", "event.action": "ssh_login",
                  "user.name": m[2], "source.ip": m[3], "source.port": int(m[4])}); return True
    m = re.match(r"Disconnected from user (\S+) (\S+) port (\d+)", r)
    if m:
        e.update({"event.category": ["session"], "event.type": ["end"], "user.name": m[1], "source.ip": m[2], "source.port": int(m[3])}); return True
    return False

NGINX = re.compile(r'(\S+) - \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d+) (\d+) "[^"]*" "([^"]*)"')
def p_nginx(r, e):
    m = NGINX.match(r)
    if not m: return False
    e["@timestamp"] = z(datetime.strptime(m[2], "%d/%b/%Y:%H:%M:%S %z"))
    e.update({"source.ip": m[1], "http.request.method": m[3], "url.path": m[4].split("?")[0], "http.response.status_code": int(m[5]),
              "http.response.body.bytes": int(m[6]), "user_agent.original": m[7], "event.category": ["web"]}); return True

P5V1 = re.compile(r'(\S+) - \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d+) (\d+) "([^"]*)" rt=(\S+) rid=(\S+)')
def p_p5v1_nginx(r, e):
    m = P5V1.match(r)
    if not m: return False
    e["@timestamp"] = z(datetime.fromisoformat(m[2]))
    e.update({"source.ip": m[1], "http.request.method": m[3], "url.path": m[4].split("?")[0], "http.response.status_code": int(m[5]),
              "http.response.body.bytes": int(m[6]), "user_agent.original": m[7], "event.duration": int(float(m[8]) * 1e9),
              "http.request.id": m[9], "event.category": ["web"]}); return True

WZ = re.compile(r'(\S+) - - \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d+)')
def p_werkzeug(r, e):
    m = WZ.match(r)
    if not m: return False
    e["@timestamp"] = z(datetime.strptime(m[2], "%d/%b/%Y %H:%M:%S").replace(tzinfo=LOCAL))
    e.update({"source.ip": m[1], "http.request.method": m[3], "url.path": m[4].split("?")[0], "http.response.status_code": int(m[5]), "event.category": ["web"]})
    return True

def p_events(r, e):
    d = json.loads(r)
    e.update({"@timestamp": d["@timestamp"], "event.action": d["event"], "user.name": d.get("user"), "source.ip": d["src_ip"],
              "http.request.id": d.get("request_id")})
    if "rows_returned" in d: e["portal.rows_returned"] = d["rows_returned"]
    return True

def p_syslog(r, e, attrs):
    m = re.match(r"<\d+>1 (\S+) (\S+) (\S+) \S+ \S+ \S+ (.*)", r)
    if not m: return False
    e["@timestamp"] = z(datetime.fromisoformat(m[1])); e["host.name"] = m[2]
    q = re.search(r"query\[(\w+)\] (\S+) from (\S+)", m[4])
    if q: e.update({"event.category": ["network"], "dns.question.type": q[1], "dns.question.name": q[2], "source.ip": q[3]})
    return True

def p_auditd(r, e):
    m = re.match(r"type=(\S+) msg=audit\((\d+\.\d+):(\d+)\): (.*)", r)
    if not m: return False
    kv = dict(re.findall(r'(\w+)=("[^"]*"|\S+)', m[4]))
    e.update({"@timestamp": z(datetime.fromtimestamp(float(m[2]), timezone.utc)), "auditd.sequence": int(m[3]), "auditd.record_type": m[1]})
    if m[1] == "SYSCALL":
        e.update({"event.category": ["process"], "event.type": ["start"], "process.pid": int(kv["pid"]), "process.parent.pid": int(kv["ppid"]),
                  "user.id": kv["uid"], "process.executable": kv.get("exe", "").strip('"')})
    elif m[1] == "EXECVE":
        e["process.args"] = [kv[f"a{i}"].strip('"') for i in range(int(kv["argc"]))]
    elif m[1] == "PROCTITLE":
        e["process.command_line"] = bytes.fromhex(kv["proctitle"]).decode().replace("\x00", " ")
    return True

def p_cloud(r, e):
    m = re.match(r"(\S+) by (\S+)", r)
    if not m: return False
    e.update({"cloud.provider": "aws", "event.action": m[1], "event.category": ["configuration"], "event.type": ["change"]}); return True

def p_restic(r, e, attrs):
    e["restic.snapshot_count"] = int(attrs["restic.snapshot_count"]); return True

def normalize(rec):
    src, raw = rec["source"], rec["raw"]
    e = {"event.original": raw, "event.dataset": src, "host.name": rec["resource"].get("host.name")}
    if rec["time_ns"]: e["@timestamp"] = from_ns(rec["time_ns"])
    try:
        ok = {"sshd.auth": lambda: p_sshd(raw, e), "nginx.access": lambda: p_nginx(raw, e), "p5v1.nginx.access": lambda: p_p5v1_nginx(raw, e),
              "p5v1.werkzeug": lambda: p_werkzeug(raw, e), "p5v1.portal.events": lambda: p_events(raw, e),
              "syslog.dnsmasq": lambda: p_syslog(raw, e, rec["attributes"]), "auditd.exec": lambda: p_auditd(raw, e),
              "cloud.audit": lambda: p_cloud(raw, e), "restic.inventory": lambda: p_restic(raw, e, rec["attributes"])}[src]()
    except Exception as x:
        ok = False; e["error.message"] = f"{type(x).__name__}: {x}"
    if not ok: e.setdefault("tags", []).append("_parse_failure")
    if "@timestamp" not in e and rec["observed_ns"]:
        e["@timestamp"] = from_ns(rec["observed_ns"]); e.setdefault("tags", []).append("timestamp_from_observed")
    return {k: v for k, v in e.items() if v is not None}

if __name__ == "__main__":
    for line in open(sys.argv[1]): print(json.dumps(normalize(json.loads(line))))
