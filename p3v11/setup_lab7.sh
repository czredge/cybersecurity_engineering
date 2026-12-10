#!/usr/bin/env bash
# setup_lab7.sh: create fictional clinic files and a verified backup in /srv/examplevet/lab7 (lab VM only).
set -euo pipefail
L=/srv/examplevet/lab7
rm -rf "$L"; mkdir -p "$L"/share/{records,invoices,letters} "$L/backup"
cd "$L/share"
for i in $(seq -w 1 18); do printf 'client C10%s\npet record (fictional)\n' "$i" > "records/C10$i.txt"; done
for i in $(seq -w 1 12); do printf 'invoice INV-26%s, fictional\n' "$i" > "invoices/INV-26$i.txt"; done
for i in $(seq -w 1 6); do printf 'reminder letter %s, fictional\n' "$i" > "letters/reminder-$i.txt"; done
cd "$L"
tar czf backup/share-2026-11-01.tgz -C "$L" share
(cd share && find . -type f -exec sha256sum {} + | sort -k2) > backup/share-2026-11-01.sha256
find "$L/share" -type f -exec touch -d '-2 hours' {} +   # so the baseline detection is clean
echo "lab ready: $(find "$L/share" -type f | wc -l) files in $L/share; backup in $L/backup"
