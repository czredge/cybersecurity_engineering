#!/usr/bin/env bash
# restore_and_verify.sh: restore last night's backup to a NEW folder and verify every file against the manifest.
set -euo pipefail
backup=${1:-/srv/examplevet/lab7/backup/share-2026-11-01.tgz}
manifest=${backup%.tgz}.sha256
dest=$(mktemp -d /srv/examplevet/lab7/restore-XXXX)
start=$(date +%s.%N)
tar xzf "$backup" -C "$dest"
(cd "$dest/share" && sha256sum -c --quiet "$manifest") && result=OK || result=FAILED
end=$(date +%s.%N)
echo "restored to $dest/share: $(find "$dest/share" -type f | wc -l) files, verification $result, $(printf '%.2f' "$(echo "$end - $start" | bc)") s"
[[ $result == OK ]]
