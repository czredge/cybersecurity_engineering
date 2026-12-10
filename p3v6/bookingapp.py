#!/usr/bin/env python3
"""bookingapp.py: a deliberately flawed mini booking app for ExampleVet threat-modeling practice.

LAB ONLY. Runs on 127.0.0.1. Fictional data. Contains intentional security flaws:
  - /api/appointments/<id> doesn't check that the appointment belongs to the logged-in client (IDOR)
  - /login answers differently for unknown emails and wrong passwords (account enumeration)
  - no limit on login attempts
  - cancellations aren't logged with who did them

  python3 bookingapp.py            # flawed version
  python3 bookingapp.py --fixed    # ownership check, uniform login errors, attempt limit, audit log
"""
import sys
import time

from flask import Flask, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

FIXED = "--fixed" in sys.argv
app = Flask(__name__)
app.secret_key = "lab-only-not-secret"  # fine for a local lab; never in production

CLIENTS = {"alex@example.com": {"id": "C1001", "pw": generate_password_hash("biscuit-2026")},
           "sam@example.com": {"id": "C1002", "pw": generate_password_hash("miso-2026")}}
APPTS = {"A501": {"client": "C1001", "pet": "Biscuit (dog)", "when": "2026-11-07 09:30", "note": "limping, left foreleg"},
         "A502": {"client": "C1002", "pet": "Miso (cat)", "when": "2026-11-09 14:00", "note": "weight loss; bloods"}}
FAILS = {}
AUDIT = []


@app.post("/login")
def login():
    email, pw = request.json.get("email", ""), request.json.get("password", "")
    if FIXED and FAILS.get(email, 0) >= 5:
        return jsonify(error="too many attempts; try again later"), 429
    user = CLIENTS.get(email)
    if not user:
        return jsonify(error="invalid email or password" if FIXED else "no account with that email"), 401
    if not check_password_hash(user["pw"], pw):
        FAILS[email] = FAILS.get(email, 0) + 1
        return jsonify(error="invalid email or password" if FIXED else "wrong password"), 401
    FAILS.pop(email, None)
    session["client"] = user["id"]
    return jsonify(ok=True, client=user["id"])


@app.get("/api/appointments/<appt_id>")
def get_appt(appt_id):
    if "client" not in session:
        return jsonify(error="log in first"), 401
    appt = APPTS.get(appt_id)
    if not appt or (FIXED and appt["client"] != session["client"]):
        return jsonify(error="not found"), 404
    return jsonify(id=appt_id, **appt)


@app.delete("/api/appointments/<appt_id>")
def cancel(appt_id):
    if "client" not in session:
        return jsonify(error="log in first"), 401
    appt = APPTS.get(appt_id)
    if not appt or (FIXED and appt["client"] != session["client"]):
        return jsonify(error="not found"), 404
    APPTS.pop(appt_id)
    if FIXED:
        AUDIT.append({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "client": session["client"], "action": "cancel", "appt": appt_id,
                      "ip": request.remote_addr})
    return jsonify(ok=True, cancelled=appt_id)


@app.get("/admin/audit")
def audit():
    return jsonify(AUDIT)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001)
