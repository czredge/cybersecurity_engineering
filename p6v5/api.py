#!/usr/bin/env python3
"""api.py (LAB ONLY): the search API from P6-V2, protected.
HTTPS only (lab CA); a Bearer API key per caller, stored as SHA-256, with a role, an expiry and a revoked flag.
Each request: SET ROLE to the key's role (so tenant policies apply), query, RESET ROLE, and write an audit record, allowed or not."""
import datetime as dt, hashlib, json, ssl, psycopg
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
CREDS = json.load(open("pg/.creds"))
DSN = f"host=127.0.0.1 port=5546 dbname=postgres user=api_gateway password={CREDS['api_gateway']} sslmode=verify-full sslrootcert=tls/ca.crt"
ROUTES = {"/events": ({"analyst_north", "analyst_south"}, "SELECT ts::text, user_name, host(source_ip), action FROM siem.events WHERE user_name = %s ORDER BY ts", ["user"]),
          "/cases": ({"analyst_north", "analyst_south"}, "SELECT id, title, status FROM siem.cases ORDER BY id", []),
          "/summary": ({"manager_north"}, "SELECT tenant, status, cases FROM siem.case_summary ORDER BY 1, 2", [])}
class H(BaseHTTPRequestHandler):
    def reply(self, code, body, c, key_id, decision, rows=None):
        c.execute("INSERT INTO siem.audit_log (actor, key_id, request, decision, rows_returned) VALUES (%s,%s,%s,%s,%s)",
                  (self.client_address[0], key_id, self.path, decision, rows))
        b = json.dumps(body).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        with psycopg.connect(DSN, autocommit=True) as c:
            auth = self.headers.get("Authorization", "")
            key = auth[7:] if auth.startswith("Bearer ") else ""
            row = c.execute("SELECT key_id, role_name, expires, revoked FROM siem.api_keys WHERE key_sha256 = %s",
                            (hashlib.sha256(key.encode()).hexdigest(),)).fetchone() if key else None
            if not row: return self.reply(401, {"error": "missing or unknown API key"}, c, None, "deny: no valid key")
            kid, role, exp, rev = row
            if rev or exp < dt.date.today(): return self.reply(401, {"error": "key expired or revoked"}, c, kid, "deny: expired/revoked")
            u = urlparse(self.path); r = ROUTES.get(u.path)
            if not r: return self.reply(404, {"error": "no such route"}, c, kid, "deny: no route")
            allowed, sql, params = r
            if role not in allowed: return self.reply(403, {"error": f"{role} may not call {u.path}"}, c, kid, f"deny: {role} not allowed")
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            c.execute(f"SET ROLE {role}")
            try: rows = c.execute(sql, [q.get(p) for p in params]).fetchall()
            finally: c.execute("RESET ROLE")
            self.reply(200, rows, c, kid, f"allow as {role}", len(rows))
    def log_message(self, *a): pass
s = ThreadingHTTPServer(("127.0.0.1", 8443), H)
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.minimum_version = ssl.TLSVersion.TLSv1_2
ctx.load_cert_chain("tls/api.crt", "tls/api.key"); s.socket = ctx.wrap_socket(s.socket, server_side=True)
s.serve_forever()
