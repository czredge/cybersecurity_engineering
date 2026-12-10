#!/usr/bin/env bash
# ioc_check.sh: compare files against a list of known-bad SHA-256 hashes (one per line, # comments allowed).
# Usage: ioc_check.sh blocklist.txt FILE...
set -euo pipefail
list=$1; shift; rc=0
for f in "$@"; do
  h=$(sha256sum "$f" | cut -d' ' -f1)
  if grep -qx "$h" <(grep -v '^#' "$list"); then echo "BLOCK  $f  sha256 ${h:0:16}…  known bad"; rc=1
  else echo "pass   $f  sha256 ${h:0:16}…  not on the list"; fi
done
exit $rc
