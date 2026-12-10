#!/usr/bin/env bash
# backup.sh: encrypted, versioned backup of the share with restic (LAB ONLY, root).
# The repository is a separate directory here; in production it's offsite, with credentials the server
# can't use to delete (P3-V3/P3-V7: separate write-only credentials, object lock).
set -uo pipefail
cd "$(dirname "$0")" || exit 1
export RESTIC_REPOSITORY=${RESTIC_REPOSITORY:-/srv/examplevet/lab45-backup}
export RESTIC_PASSWORD_FILE=${RESTIC_PASSWORD_FILE:-/root/.restic-lab45}
S=/srv/examplevet/lab45/share
[[ -f $RESTIC_PASSWORD_FILE ]] || { (umask 077; openssl rand -base64 32 > "$RESTIC_PASSWORD_FILE"); }
restic cat config >/dev/null 2>&1 || restic init --quiet
mapfile -t paths < <(sed "s|^|$S/|" backup-paths.txt)
for p in "${paths[@]}"; do [[ -e $p ]] || { echo "ERROR: backup path $p does not exist: refusing to run a partial backup" >&2; exit 2; }; done
restic backup --quiet --tag share "${paths[@]}"; rc=$?
echo "restic backup exit code: $rc"
restic forget --quiet --tag share --keep-daily 7 --keep-weekly 4 --keep-monthly 12 --prune >/dev/null
restic check --quiet && echo "restic check: ok"
exit $rc
