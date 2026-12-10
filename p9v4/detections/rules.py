"""Detection rules for the P9-V4 map (LAB). Each returns a list of (dedupe_key, event_time_or_None, detail).
DET-007/008/009 are P8-V8's rules; DET-010 to DET-014 are new. Sources are the lab's live logs."""
import base64, grp, json, re, subprocess
COL = "/home/student/labs/cybersecurity_engineering/p5v2/col"; PGLOG = "/home/student/labs/cybersecurity_engineering/p5v7/pg/server.log"
ADMIN_SOURCES = {"127.0.0.10"}
def _lines(p):
    try: return open(p, errors="replace").read().splitlines()
    except OSError: return []
def _rec():
    for i, l in enumerate(_lines(f"{COL}/cloud_recording.jsonl")):
        try: r = json.loads(l)
        except ValueError: continue
        h = r["headers"]; b = r.get("body") or ""
        if r.get("body_encoded"):
            try: b = base64.b64decode(b).decode("utf-8", "replace")
            except Exception: pass
        k = re.search(r"Credential=(\w+)", h.get("Authorization", ""))
        yield i, h.get("X-Amz-Date"), r.get("method"), r.get("url", ""), (h.get("X-Amz-Target") or ""), str(b), (k[1] if k else "?")
def det_007():   # P8-V8: cloud audit trail stopped, deleted or narrowed
    return [(f"rec{i}", d, f"{t.rsplit('.', 1)[-1]} by {k}") for i, d, m, u, t, b, k in _rec()
            if t.rsplit(".", 1)[-1] in {"StopLogging", "DeleteTrail", "UpdateTrail", "PutEventSelectors"}]
def admins_v1(): return {"vetadmin"}                                             # P8-V8 as shipped
def admins_v2(): return set(grp.getgrnam("role-admins").gr_mem) | {"vetadmin"}   # v2: the admin group (C01/CHG-0111), not a hard-coded name
ADMINS = admins_v1
def det_008():   # admin SSH login from an unapproved source
    out = []
    for i, l in enumerate(_lines(f"{COL}/sshd.log")):
        m = re.search(r"Accepted publickey for (\S+) from (\S+) port \d+ ssh2: \S+ (SHA256:\S+)", l)
        if m and m[1] in ADMINS() and m[2] not in ADMIN_SOURCES: out.append((f"sshd{i}", None, f"{m[1]} from {m[2]} key {m[3][:20]}…"))
    return out
def det_009():   # P8-V8: hex-encoded DNS labels that decode to text
    hits = {}
    for l in _lines(f"{COL}/dns.log"):
        m = re.search(r"query\[\w+\] (\S+) from", l)
        if not m: continue
        lab, _, parent = m[1].partition(".")
        if len(lab) >= 8 and len(lab) % 2 == 0 and re.fullmatch(r"[0-9a-f]+", lab) and all(32 <= c < 127 for c in bytes.fromhex(lab)):
            hits.setdefault(parent, []).append(bytes.fromhex(lab).decode())
    return [(f"dns:{p}:{len(v)}", None, f"{p}: {len(v)} label(s) '{''.join(v)[:40]}'") for p, v in hits.items()]
def det_010():   # SSH key added to an admin's authorized_keys (needs the audit watch: key ssh_keys)
    r = subprocess.run(["ausearch", "-k", "ssh_keys", "-i", "--start", "today"], capture_output=True, text=True).stdout
    out = []
    for ev in r.split("----"):
        if "authorized_keys" in ev and re.search(r"nametype=(NORMAL|CREATE)", ev) and "syscall=" in ev:
            eid = re.search(r"msg=audit\(([^)]+)\)", ev); au = re.search(r" auid=(\S+)", ev); ex = re.search(r" exe=(\S+)", ev)
            out.append((f"audit{eid[1] if eid else '?'}", None, f"authorized_keys written by auid={au[1] if au else '?'} exe={ex[1] if ex else '?'}"))
    return out
def det_011():   # cloud access key created
    return [(f"rec{i}", d, f"CreateAccessKey by {k}: {re.search(r'UserName=([^&]+)', b)[1] if 'UserName=' in b else '?'}") for i, d, m, u, t, b, k in _rec() if "Action=CreateAccessKey" in b]
EXPORT_READERS = set()   # nothing reads exports/ in normal operation; restore tests are registered
def det_012():   # client export read
    return [(f"rec{i}", d, f"GET {u.split('4566')[-1][:60]} by {k}") for i, d, m, u, t, b, k in _rec() if m == "GET" and "/exports/" in u and k not in EXPORT_READERS]
def det_013():   # backup version delete attempt
    return [(f"rec{i}", d, f"DELETE {u.split('4566')[-1][:70]} by {k}") for i, d, m, u, t, b, k in _rec() if m == "DELETE" and "backups" in u and "versionId=" in u]
def det_014():   # assistant identity denied (needs the user name in each Postgres log line)
    return [(f"pg{i}", None, l[:120]) for i, l in enumerate(_lines(PGLOG)) if "permission denied" in l and re.search(r"user=assistant\b", l)]
RULES = {"DET-007": det_007, "DET-008": det_008, "DET-009": det_009, "DET-010": det_010, "DET-011": det_011, "DET-012": det_012, "DET-013": det_013, "DET-014": det_014}
def det_000():   # telemetry health: a dead source is a blind spot, so it pages too (added after run 1, when every source was down and nothing paged)
    import socket
    def up(port):
        s = socket.socket(); s.settimeout(1)
        try: s.connect(("127.0.0.1", port)); return True
        except OSError: return False
        finally: s.close()
    checks = {"sshd log (2222)": up(2222), "cloud recorder (4566)": up(4566), "Postgres log (5544)": up(5544),
              "auditd": subprocess.run(["pgrep", "-x", "auditd"], capture_output=True).returncode == 0,
              "dnsmasq query log": subprocess.run(["pgrep", "-f", "dnsmasq.*log-queries"], capture_output=True).returncode == 0}
    return [(f"down:{k}", None, f"telemetry source down: {k}") for k, ok in checks.items() if not ok]
RULES = {"DET-000": det_000, **RULES}
