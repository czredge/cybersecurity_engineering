#!/usr/bin/env python3
"""C10 prototype (LAB): accept a payment webhook only if it is signed with the shared secret, recent, and not seen before.
Signature format modelled on common providers: header 't=<unix>,v1=<hex HMAC-SHA256 of "t.body">'. The secret is a lab value."""
import hashlib, hmac, json, time
SECRET = b"whsec_lab_only_example"; TOLERANCE = 300; SEEN = set()
def sign(body: bytes, t: int, secret=SECRET): return f"t={t},v1=" + hmac.new(secret, f"{t}.".encode() + body, hashlib.sha256).hexdigest()
def verify(body: bytes, header: str, now=None):
    now = int(now or time.time())
    try: parts = dict(p.split("=", 1) for p in header.split(",")); t = int(parts["t"]); sig = parts["v1"]
    except Exception: return False, "malformed signature header"
    if abs(now - t) > TOLERANCE: return False, "timestamp outside 5 min"
    want = hmac.new(SECRET, f"{t}.".encode() + body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(want, sig): return False, "bad signature"
    eid = json.loads(body)["event_id"]
    if eid in SEEN: return False, "replayed event_id"
    SEEN.add(eid); return True, "accepted"
