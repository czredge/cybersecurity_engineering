#!/usr/bin/env python3
"""Acceptance test for C10: forged, tampered, stale and replayed webhooks are rejected; a genuine one is accepted once."""
import json, sys, time
sys.path.insert(0, "."); import webhook as w
now = int(time.time()); body = json.dumps({"event_id": "evt_lab_1", "order": "ORD-1001", "status": "paid", "amount": 2000}).encode()
cases = [("no signature (today's design, F6)", body, "", False),
         ("forged: signed with the wrong secret", body, w.sign(body, now, b"guess"), False),
         ("tampered: amount changed after signing", body.replace(b"2000", b"20"), w.sign(body, now), False),
         ("stale: signed 10 min ago", body, w.sign(body, now - 600), False),
         ("genuine", body, w.sign(body, now), True),
         ("replay of the genuine one", body, w.sign(body, now), False)]
F = 0
for name, b, h, want in cases:
    ok, why = w.verify(b, h, now); good = ok == want; F += not good
    print(f"{'PASS' if good else 'FAIL'} {name:40} → {why}")
sys.exit(1 if F else 0)
