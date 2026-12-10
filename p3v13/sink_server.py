#!/usr/bin/env python3
"""sink_server.py: LAB ONLY. Accepts HTTP PUT/POST uploads and discards them (stands in for an attacker
server, an offsite backup service or a cloud drive). Usage: sink_server.py BIND_IP PORT"""
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class H(BaseHTTPRequestHandler):
    def _sink(self):
        n = int(self.headers.get("Content-Length", 0)); left = n
        while left > 0: left -= len(self.rfile.read(min(65536, left)))
        self.send_response(201); self.end_headers(); self.wfile.write(b"stored\n")
    do_PUT = do_POST = _sink
    def log_message(self, *a): pass
ThreadingHTTPServer((sys.argv[1], int(sys.argv[2])), H).serve_forever()
