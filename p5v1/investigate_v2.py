"""investigate_v2.py RUN_DIR: the same questions, answered with v2's evidence and the request_id join (LAB ONLY)."""
import json, re, sys
d = sys.argv[1]
A = {m.group(8): m.groups() for m in (re.match(r'(\S+) .*?\[(\S+)\] "(\S+) (\S+) [^"]*" (\d+) (\d+) "([^"]*)".* rid=(\S+)', l) for l in open(f"{d}/access.log"))}
ev = [json.loads(l) for l in open(f"{d}/events.jsonl")]
sp = [json.loads(l) for l in open(f"{d}/spans.jsonl")]
S = {s["attributes"].get("request.id"): s for s in sp if s["parent_id"] is None and s["attributes"].get("request.id")}
f = [e for e in ev if e["event"] == "login_failure"]
print(f"Q1 guessing?      yes  {len(f)} login_failure for {sorted({e['user'] for e in f})} from {sorted({e['src_ip'] for e in f})}, "
      f"{f[0]['@timestamp'][11:19]}–{f[-1]['@timestamp'][11:19]} UTC")
ok = [e for e in ev if e["event"] == "login_success" and e["src_ip"] in {x['src_ip'] for x in f}]
print(f"Q2 account?       yes  login_success {ok[0]['user']} from {ok[0]['src_ip']} at {ok[0]['@timestamp'][11:19]} UTC")
rid = ok[0]["request_id"]
print(f"Q3 from where?    yes  {ok[0]['src_ip']} · access.log for request {rid[:8]}…: user agent {A[rid][6]!r}")
da = [e for e in ev if e["event"] == "data_access" and e["user"] == ok[0]["user"] and e["src_ip"] == ok[0]["src_ip"]]
print(f"Q4 what was read? yes  {len(da)} data_access by {ok[0]['user']} from {ok[0]['src_ip']}: {sum(e['rows_returned'] for e in da)} client rows, "
      f"{da[0]['@timestamp'][11:19]}–{da[-1]['@timestamp'][11:19]} UTC; includes Tom Patel: {any(e['query'] == 'Tom Patel' for e in da)}")
joined = [e for e in da if e["request_id"] in A and e["request_id"] in S]
print(f"Q5 same actor?    yes  user + src_ip on the login and every search; {len(joined)}/{len(da)} searches join to access.log AND a trace by request_id")
other = [e for e in ev if e["event"] == "data_access" and e["src_ip"] != ok[0]["src_ip"]]
print(f"   (not the attacker: {len(other)} searches by {sorted({e['user'] for e in other})} from {sorted({e['src_ip'] for e in other})})")
