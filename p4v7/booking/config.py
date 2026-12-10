"""booking-mini configuration. Secrets come from the environment, never from this file (LAB, fictional)."""
import os, sys

# Secrets can come from a file mounted read-only into the container (BOOKING_SECRETS_FILE=/run/secrets/booking.env),
# so they never appear in the image or in `docker inspect`.
_f = os.environ.get("BOOKING_SECRETS_FILE")
if _f:
    for line in open(_f):
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v)

def _required(name):
    v = os.environ.get(name)
    if not v:
        sys.exit(f"refusing to start: {name} is not set (see secrets.env.example)")
    return v

SECRET_KEY = _required("BOOKING_SECRET_KEY")
DATABASE_URL = _required("BOOKING_DATABASE_URL")
PAYMENT_API_KEY = _required("BOOKING_PAYMENT_API_KEY")
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = os.environ.get("BOOKING_HTTPS", "1") == "1"   # lab runs plain HTTP on 127.0.0.1: set BOOKING_HTTPS=0
