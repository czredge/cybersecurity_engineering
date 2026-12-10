#!/usr/bin/env python3
"""make_keys.py (LAB ONLY): issue the four lab API keys. Stores SHA-256 hashes in siem.api_keys; the plain keys go to pg/.apikeys (0600)."""
import secrets, hashlib, json, os, psycopg
adm = open("pg/.adminpw").read().strip()
keys = {"k-analyst-north": ("analyst_north", "2027-02-01"), "k-analyst-south": ("analyst_south", "2027-02-01"),
        "k-manager-north": ("manager_north", "2027-02-01"), "k-old-analyst": ("analyst_north", "2026-10-01")}
plain = {}
with psycopg.connect(f"host=127.0.0.1 port=5546 user=postgres password={adm} sslmode=verify-full sslrootcert=tls/ca.crt dbname=postgres", autocommit=True) as c:
    for kid, (role, exp) in keys.items():
        k = "lab_" + secrets.token_urlsafe(24); plain[kid] = k
        c.execute("INSERT INTO siem.api_keys VALUES (%s,%s,%s,%s,false) ON CONFLICT (key_id) DO UPDATE SET key_sha256 = excluded.key_sha256",
                  (kid, hashlib.sha256(k.encode()).hexdigest(), role, exp))
with open(os.open("pg/.apikeys", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(plain, f, indent=1)
print("issued:", ", ".join(plain))
