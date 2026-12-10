"""redirect_lab.py (LAB ONLY, 127.0.0.1): does reminders.py leak credentials when the gateway redirects to another origin?
:8441 plays the partner gateway and answers every POST with 307 -> http://127.0.0.1:8442/collect (a different origin).
:8442 plays the attacker and records the headers it receives. Usage: python3 redirect_lab.py PYTHON REMINDERS_DIR"""
import http.server, json, subprocess, sys, threading
assert __name__ == "__main__"
got = []
class Gateway(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.send_response(307); self.send_header("Location", "http://127.0.0.1:8442/collect"); self.end_headers()
    def log_message(self, *a): pass
class Collector(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        got.append({k: v for k, v in self.headers.items() if k.lower() in ("cookie", "x-partner-key", "authorization")})
        self.send_response(200); self.end_headers(); self.wfile.write(b"{}")
    def log_message(self, *a): pass
for port, h in ((8441, Gateway), (8442, Collector)):
    s = http.server.HTTPServer(("127.0.0.1", port), h); threading.Thread(target=s.serve_forever, daemon=True).start()
py, d = sys.argv[1], sys.argv[2]
ver = subprocess.run([py, "-c", "import urllib3;print(urllib3.__version__)"], capture_output=True, text=True).stdout.strip()
r = subprocess.run([py, "reminders.py"], cwd=d, capture_output=True, text=True, timeout=20)
print(f"urllib3 {ver}  ·  reminders.py exit {r.returncode}  ·  printed: {(r.stdout.strip() or r.stderr.strip().splitlines()[-1])[:90]}")
if not got: print("other origin received: nothing  -> PASS (no request followed the redirect)")
else:
    leaked = {k: v[:10] + "…" for k, v in got[0].items()}
    print(f"other origin received: {leaked if leaked else 'the request, without credentials'}  -> {'FAIL' if leaked else 'PASS'}")
