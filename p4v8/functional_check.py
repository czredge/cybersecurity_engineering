"""functional_check.py (LAB ONLY): the fixed client still delivers when the gateway answers normally (202, no redirect)."""
import http.server, json, subprocess, sys, threading
assert __name__ == "__main__"
got = []
class Gateway(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        got.append(json.loads(self.rfile.read(int(self.headers["Content-Length"])))); self.send_response(202); self.end_headers()
    def log_message(self, *a): pass
s = http.server.HTTPServer(("127.0.0.1", 8441), Gateway); threading.Thread(target=s.serve_forever, daemon=True).start()
r = subprocess.run([sys.argv[1], "reminders.py"], cwd=sys.argv[2], capture_output=True, text=True, timeout=20)
print(f"status printed: {r.stdout.strip()}  ·  gateway received: {got[0]['text'][:60]}…" if got else f"FAIL: {r.stderr[-200:]}")
