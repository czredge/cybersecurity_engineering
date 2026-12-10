#!/usr/bin/env bash
# detect_mass_change.sh: a simple detection: many files changed recently, or files with a new extension.
# Usage: detect_mass_change.sh DIR [minutes] [threshold]
set -euo pipefail
dir=$1; mins=${2:-5}; limit=${3:-20}
changed=$(find "$dir" -type f -mmin "-$mins" | wc -l)
encrypted=$(find "$dir" -type f -name '*.age' | wc -l)
notes=$(find "$dir" -type f -iname 'read_me*' | wc -l)
echo "files changed in the last $mins min: $changed   *.age files: $encrypted   ransom notes: $notes"
if (( changed > limit || encrypted > 0 || notes > 0 )); then
  echo "ALERT  possible ransomware in $dir: isolate the host, then call the incident lead"
  exit 1
fi
echo "OK"
