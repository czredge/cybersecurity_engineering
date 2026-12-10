"""booking-mini: a deliberately flawed lab app (LAB ONLY, fictional data). Runs on 127.0.0.1:5002."""
import sqlite3
from flask import Flask, session, request, jsonify, abort

app = Flask(__name__)
app.config.from_object("config")
USERS = {"alice": {"password": "lab-alice", "role": "staff"}}            # fictional lab account

db = sqlite3.connect(":memory:", check_same_thread=False)
db.executescript("CREATE TABLE clients(id INTEGER, name TEXT, phone TEXT);"
                 "INSERT INTO clients VALUES (1,'Sam Rivera','555-0101'),(2,'Alex Chen','555-0102'),(3,'Jo Patel','555-0103');")

@app.post("/login")
def login():
    u = USERS.get(request.form.get("user", ""))
    if not u or u["password"] != request.form.get("password"): abort(401)
    session["user"], session["role"] = request.form["user"], u["role"]
    return {"ok": True, "role": u["role"]}

@app.get("/admin/reports")
def reports():
    if session.get("role") != "admin": abort(403)
    return {"report": "monthly revenue (fictional)", "viewer": session.get("user")}

@app.get("/search")
def search():
    if "user" not in session: abort(401)
    q = request.args.get("name", "")
    rows = db.execute("SELECT name, phone FROM clients WHERE name = ?", (q,)).fetchall()  # parameterized
    return jsonify(rows)

if __name__ == "__main__":
    import os
    app.run(host=os.environ.get("BOOKING_BIND", "127.0.0.1"), port=5002)
