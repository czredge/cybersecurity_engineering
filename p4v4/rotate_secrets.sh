#!/usr/bin/env bash
# rotate_secrets.sh: LAB ONLY. Writes NEW secrets to /etc/booking-mini/secrets.env for the app user.
# In real life: create the new DB password and payment key at the database and the provider first,
# deploy them, confirm the app works, then revoke the old ones. A leaked secret is rotated, not hidden.
set -euo pipefail
id bookingsvc >/dev/null 2>&1 || useradd -r -s /usr/sbin/nologin bookingsvc
install -d -m 750 -o root -g bookingsvc /etc/booking-mini
umask 077
new_key=$(python3 -c 'import secrets;print(secrets.token_hex(32))')
new_db=$(python3 -c 'import secrets;print(secrets.token_urlsafe(18))')
new_pay="pay_lab_$(python3 -c 'import secrets,string;a=string.ascii_letters+string.digits;print("".join(secrets.choice(a) for _ in range(32)))')"
cat > /etc/booking-mini/secrets.env <<ENV
BOOKING_SECRET_KEY=$new_key
BOOKING_DATABASE_URL=postgresql://booking:$new_db@db.examplevet.example:5432/booking
BOOKING_PAYMENT_API_KEY=$new_pay
BOOKING_HTTPS=0
ENV
chown bookingsvc:bookingsvc /etc/booking-mini/secrets.env; chmod 600 /etc/booking-mini/secrets.env
echo "rotated: new SECRET_KEY, DB password and payment key written to /etc/booking-mini/secrets.env (600, bookingsvc)"
echo "next: revoke the old DB password and payment key at their source; old sessions are now invalid"
