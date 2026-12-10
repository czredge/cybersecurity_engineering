#!/usr/bin/env bash
# protect.sh: apply data-policy.csv to the share (LAB ONLY, root). Access by group and ACL, misplaced data
# moved, exports past retention deleted, remaining exports encrypted for the finance manager.
set -euo pipefail
cd "$(dirname "$0")" || exit 1
S=${1:-/srv/examplevet/lab45/share}
mkdir -p keys; [[ -f keys/finance-manager.key ]] || age-keygen -o keys/finance-manager.key 2>/dev/null
chmod 600 keys/finance-manager.key; pub=$(age-keygen -y keys/finance-manager.key)
# 1. misplaced data: client details don't belong in marketing
[[ -f $S/marketing/mailing-list.csv ]] && mv "$S/marketing/mailing-list.csv" "$S/records/mailing-list.csv" && echo "moved   marketing/mailing-list.csv → records/"
# 2. access: owner group = writers; read-only groups via ACLs; nobody else
while IFS=, read -r folder _ read write _ _; do
  [[ $folder == folder ]] && continue
  d=$S/$folder; setfacl -R -b "$d"; chgrp -R "$write" "$d"
  chmod 2770 "$d"; find "$d" -type f -exec chmod 660 {} +
  setfacl -R -m "g:$write:rwX" -m d:g:"$write":rwX "$d"
  IFS=';' read -ra readers <<< "$read"
  for g in "${readers[@]}"; do [[ $g == "$write" ]] && continue; setfacl -R -m "g:$g:rX" -m d:g:"$g":rX "$d"; done
  echo "access  $folder: write=$write read=${read//;/,}"
done < data-policy.csv
# 3. retention: exports older than 30 days are deleted
while IFS= read -r f; do rm -f "$f"; echo "deleted ${f#"$S"/} (older than 30 days)"; done < <(find "$S/exports" -type f -mtime +30)
# 4. encryption at rest for exports (shred is best effort on journaling filesystems and SSDs)
for f in "$S"/exports/*.csv; do [[ -e $f ]] || continue
  age -r "$pub" -o "$f.age" "$f" && shred -u "$f" && chgrp finance "$f.age" && chmod 660 "$f.age" && echo "encrypt ${f#"$S"/} → .age (finance manager key)"
done
