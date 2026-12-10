#!/usr/bin/env python3
"""search_api.py: search. A tiny HTTP API over the store (lab stand-in for a SIEM's search API).
  GET /search?user=NAME&hours=N    GET /case?id=N
Deliberately no authentication or TLS yet: the diagram marks it, and P6-V5 fixes it."""
import json, psycopg
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
DSN = "host=127.0.0.1 port=5545 user=postgres dbname=postgres"
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        with psycopg.connect(DSN) as c:
            if u.path == "/search":
                r = c.execute("""SELECT id, ts::text, user_name, host(source_ip), source_port, user_privileged FROM events
                    WHERE user_name = %s AND ts > now() - make_interval(hours => %s) ORDER BY ts""", (q.get("user"), int(q.get("hours", 24)))).fetchall()
                out = [dict(zip(["id", "ts", "user", "source_ip", "port", "privileged"], x)) for x in r]
            elif u.path == "/case":
                r = c.execute("""SELECT k.id, k.title, k.status, k.opened_ts::text, i.added_ts::text, a.rule, e.ts::text, i.note FROM cases k
                    JOIN case_items i ON i.case_id = k.id JOIN alerts a ON a.id = i.alert_id JOIN events e ON e.id = a.event_id WHERE k.id = %s ORDER BY e.ts""", (int(q["id"]),)).fetchall()
                out = {"case": r[0][:4], "timeline": [dict(zip(["added", "rule", "event_ts", "note"], x[4:])) for x in r]} if r else {}
            else: self.send_error(404); return
        b = json.dumps(out, indent=1).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", 8088), H).serve_forever()
