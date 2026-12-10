"""investigate.py RUN_DIR: try to answer the incident's questions from each telemetry source ON ITS OWN (LAB ONLY).
Ticket: a client (Tom Patel) got a phishing text naming their pet. Was client data accessed without authorization?"""
import json, re, sys, collections
d = sys.argv[1]
acc = [l for l in open(f"{d}/access.log")]
app = [re.sub(r"\x1b\[[0-9;]*m", "", l) for l in open(f"{d}/app.log") if '"' in l]
ev = [json.loads(l) for l in open(f"{d}/events.jsonl")]
sp = [json.loads(l) for l in open(f"{d}/spans.jsonl")]
met = [l.split() for l in open(f"{d}/metrics.txt") if "=" in l]
A = [re.match(r'(\S+) .*?\[(\S+)\] "(\S+) (\S+) [^"]*" (\d+) (\d+) "([^"]*)"(?: rid=(\S+))?', l).groups() for l in acc]
out = collections.OrderedDict()
def say(q, src, verdict, detail): out.setdefault(q, []).append((src, verdict, detail)); print(f"{q}  {src:<10} {verdict:<8} {detail}")

Q = "Q1 guessing?"
m = [(t, int(x.split("=")[1])) for t, x, _ in met]; rise = [t for (t, v), (_, v0) in zip(m[1:], m) if v > v0]
say(Q, "metrics", "yes", f"login failures 0 → {m[-1][1]} between {rise[0]} and {rise[-1]} (5 s scrapes); not who" if rise else "no rise")
f = [e for e in ev if e["event"] == "login_failure"]
say(Q, "events", "yes", f"{len(f)} login_failure for {sorted({e['user'] for e in f})}, {f[0]['@timestamp'][11:19]}–{f[-1]['@timestamp'][11:19]} UTC")
a401 = [x for x in A if x[3] == "/login" and x[4] == "401"]
say(Q, "access.log", "partial", f"{len(a401)} × 401 on /login from {sorted({x[0] for x in a401})}; the user name is in the form body, not logged")
p401 = [l for l in app if "/login" in l and '" 401' in l]
say(Q, "app.log", "partial", f"{len(p401)} × 401 on /login, all from {sorted({l.split()[0] for l in p401})} (the proxy)")
s401 = [s for s in sp if s["name"] == "POST /login" and s["attributes"].get("http.status_code") == 401]
say(Q, "spans", "partial", f"{len(s401)} failed POST /login spans; user agent yes, user no")

Q = "Q2 account?"
ok = [e for e in ev if e["event"] == "login_success"]
say(Q, "events", "yes", "login_success after failures: " + ", ".join(f"{e['user']} {e['@timestamp'][11:19]}" for e in ok))
for s in ("access.log", "app.log", "spans", "metrics"): say(Q, s, "no", "no user name recorded")

Q = "Q3 from where?"
srcs = sorted({x[0] + " " + x[6] for x in a401})
say(Q, "access.log", "yes", "; ".join(srcs))
say(Q, "spans", "partial", f"user agent {sorted({s['attributes']['http.user_agent'] for s in s401})}; net.peer.ip {sorted({s['attributes']['net.peer.ip'] for s in s401})} is the proxy")
say(Q, "events", "WRONG", f"src_ip {sorted({e['src_ip'] for e in f})}: the proxy's address, not the client's")
say(Q, "app.log", "WRONG", "127.0.0.1 on every line")

Q = "Q4 what was read?"
atk = [x for x in A if x[0] == "127.0.0.50" and x[3].startswith("/search")]
hits = [x for x in atk if int(x[5]) > 3]                     # an empty result is "[]\n"
say(Q, "access.log", "partial", f"{len(atk)} searches from 127.0.0.50; {len(hits)} returned more than an empty list (inferred from response size)")
ss = [s for s in sp if s["name"] == "GET /search" and s["attributes"]["http.user_agent"].startswith("python-requests")]
ids = {s["trace_id"] for s in ss}; rows = sum(s["attributes"].get("db.rows_returned", 0) for s in sp if s["name"] == "db.query clients" and s["trace_id"] in ids)
say(Q, "spans", "yes", f"{len(ss)} searches by that user agent; db.rows_returned total {rows} (child spans, same trace)")
say(Q, "app.log", "partial", f"{sum('/search' in l for l in app)} searches with names, but every one from 127.0.0.1: can't tell staff from attacker")
say(Q, "events", "no", "no data-access events")

Q = "Q5 same actor?"
say(Q, "access.log", "assumed", "same IP and user agent for the logins and the searches; no user or session on the searches")
say(Q, "events", "no", "events stop at login"); say(Q, "spans", "no", "no user or session id; no id shared with access.log")
tp = [x for x in A if "Tom+Patel" in x[3]]
print(f"\nTom Patel looked up: " + "; ".join(f"{x[0]} {x[1][11:19]} {x[6]}" for x in tp))
json.dump(out, open(f"{d}/matrix.json", "w"), indent=1)
