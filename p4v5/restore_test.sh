#!/usr/bin/env bash
# restore_test.sh: prove the latest backup can rebuild the share, without touching the live share (LAB, root).
# Restores into a temporary directory and compares every file with the live share by SHA-256.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
export RESTIC_REPOSITORY=${RESTIC_REPOSITORY:-/srv/examplevet/lab45-backup}
export RESTIC_PASSWORD_FILE=${RESTIC_PASSWORD_FILE:-/root/.restic-lab45}
S=${SHARE:-/srv/examplevet/lab45/share}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
(cd "$S" && find . -type f -exec sha256sum {} + | sort -k2) > "$T/live"
start=$(date +%s.%N)
restic restore latest --quiet --target "$T/r" >/dev/null
secs=$(echo "$(date +%s.%N) - $start" | bc)
(cd "$T/r$S" 2>/dev/null && find . -type f -exec sha256sum {} + | sort -k2) > "$T/restored"
total=$(wc -l < "$T/live")
missing=$(join -1 2 -2 2 -v 1 "$T/live" "$T/restored" | wc -l)
differ=$(join -1 2 -2 2 "$T/live" "$T/restored" | awk '$2 != $3' | wc -l)
printf 'restore test: %d of %d live files restored identically, %d missing, %d different (restore took %.1f s)\n' \
  "$((total - missing - differ))" "$total" "$missing" "$differ" "$secs"
join -1 2 -2 2 -v 1 "$T/live" "$T/restored" | awk '{print "  missing: " $1}' | sed -n '1,3p'
[[ $missing -eq 0 && $differ -eq 0 ]]
