#!/usr/bin/env bash
# run.sh: start booking-mini with secrets from a file outside the repository (LAB).
# In production, a systemd unit's EnvironmentFile= or a secrets manager does this job.
set -euo pipefail
f=${BOOKING_SECRETS:-/etc/booking-mini/secrets.env}
[[ -r $f ]] || { echo "cannot read $f" >&2; exit 1; }
set -a
# shellcheck disable=SC1090
. "$f"
set +a
exec python3 "$(dirname "$0")/app.py"
