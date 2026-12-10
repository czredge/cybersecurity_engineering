#!/usr/bin/env bash
# access_check.sh: for each user and folder, test real read and write access against data-policy.csv. LAB ONLY, root.
set -uo pipefail
S=${1:-/srv/examplevet/lab45/share}; pass=0; fail=0
declare -A G=([alice]=clinical [bob]=frontdesk [carol]=finance)
printf '%-10s %-7s %-12s %-12s %s\n' folder user expected actual result
while IFS=, read -r folder _ read write _ _; do
  [[ $folder == folder ]] && continue
  for u in alice bob carol; do
    g=${G[$u]}; exp=none
    [[ ";$read;" == *";$g;"* || $read == staff ]] && exp="read"
    [[ ";$write;" == *";$g;"* || $write == staff ]] && exp="read+write"
    f=$(find "$S/$folder" -maxdepth 1 -type f | head -1); act=none
    if sudo -u "$u" cat "$f" >/dev/null 2>&1; then act="read"; fi
    if sudo -u "$u" touch "$S/$folder/.wtest-$u" 2>/dev/null; then rm -f "$S/$folder/.wtest-$u"; act=${act/none/write-only}; [[ $act == read ]] && act="read+write"; fi
    if [[ $act == "$exp" ]]; then r=PASS; pass=$((pass+1)); else r=FAIL; fail=$((fail+1)); fi
    printf '%-10s %-7s %-12s %-12s %s\n' "$folder" "$u" "$exp" "$act" "$r"
  done
done < "$(dirname "$0")/data-policy.csv"
echo; echo "$pass passed, $fail failed"; [[ $fail -eq 0 ]]
