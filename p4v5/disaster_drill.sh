#!/usr/bin/env bash
# disaster_drill.sh: LAB ONLY. Breaks the lab share on purpose, restores it from the latest backup, and verifies it.
# Run restore_test.sh first: a drill on data that isn't in the backup destroys it.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
export RESTIC_REPOSITORY=${RESTIC_REPOSITORY:-/srv/examplevet/lab45-backup}
export RESTIC_PASSWORD_FILE=${RESTIC_PASSWORD_FILE:-/root/.restic-lab45}
S=/srv/examplevet/lab45/share
[[ $(realpath "$S") == /srv/examplevet/lab45/share ]] || { echo "refusing: lab share only" >&2; exit 2; }
./restore_test.sh >/dev/null || { echo "refusing: restore_test.sh fails, fix the backup first" >&2; exit 2; }
(cd "$S" && find . -type f -exec sha256sum {} + | sort -k2) > /tmp/drill-before
(cd "$S" && getfacl -R -p . 2>/dev/null) > /tmp/drill-acl-before
rm -rf "$S/treatment"; for f in "$S"/records/C200*.txt; do echo "encrypted by lab ransomware" > "$f"; done
echo "drill: treatment/ deleted, records/C2001-C2009 overwritten"
start=$(date +%s.%N); T=$(mktemp -d)
restic restore latest --quiet --target "$T" >/dev/null && rsync "${RSYNC_OPTS:--aAX}" --delete "$T$S/" "$S/"; rm -rf "$T"   # -A -X: ACLs and xattrs too
secs=$(echo "$(date +%s.%N) - $start" | bc)
(cd "$S" && find . -type f -exec sha256sum {} + | sort -k2) > /tmp/drill-after
(cd "$S" && getfacl -R -p . 2>/dev/null) > /tmp/drill-acl-after
cmp -s /tmp/drill-before /tmp/drill-after && data=identical || data=DIFFERENT
cmp -s /tmp/drill-acl-before /tmp/drill-acl-after && acl=identical || acl="DIFFERENT ($(diff /tmp/drill-acl-before /tmp/drill-acl-after | grep -c '^<') entries lost)"
printf 'drill: restored in %.1f s · data: %s (%d files) · permissions and ACLs: %s\n' "$secs" "$data" "$(wc -l < /tmp/drill-after)" "$acl"
[[ $data == identical && $acl == identical ]]
