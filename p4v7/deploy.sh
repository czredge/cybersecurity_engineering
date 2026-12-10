#!/usr/bin/env bash
# deploy.sh IMAGE@DIGEST: verify the signature, then run booking-mini with least privilege (LAB).
set -euo pipefail
cd "$(dirname "$0")" || exit 1
IMG=$1
[[ $IMG == *@sha256:* ]] || { echo "refusing: deploy by digest, not by tag" >&2; exit 2; }
COSIGN_PASSWORD='' cosign verify --key cosign.pub --insecure-ignore-tlog=true --allow-insecure-registry "$IMG" >/dev/null 2>&1 \
  || { echo "refusing: no valid signature for $IMG" >&2; exit 3; }
docker rm -f booking >/dev/null 2>&1 || true
docker run -d --name booking \
  --user 10001 --read-only --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --cap-drop ALL --security-opt no-new-privileges \
  --pids-limit 100 --memory 256m \
  -p 127.0.0.1:5002:5002 \
  -v /etc/booking-mini/container.env:/run/secrets/booking.env:ro -e BOOKING_SECRETS_FILE=/run/secrets/booking.env \
  "$IMG" >/dev/null
echo "deployed $IMG (signature verified)"
