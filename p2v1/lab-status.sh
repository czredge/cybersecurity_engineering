#!/usr/bin/env bash
# lab-status.sh: one line per check, and an exit code that says whether all passed.
# Exit 0: every check passed. Exit 1: at least one failed.
# Reference version for P2-V1. Compare it with yours.

fail=0

for svc in nginx ssh; do
  if systemctl is-active --quiet "$svc"; then
    echo "OK   service $svc"
  else
    echo "FAIL service $svc"
    fail=1
  fi
done

used=$(df --output=pcent / | tail -1 | tr -dc '0-9')
if [ "$used" -lt 90 ]; then
  echo "OK   disk / ${used}%"
else
  echo "FAIL disk / ${used}%"
  fail=1
fi

gw=$(ip route | awk '/^default/ {print $3; exit}')
if [ -z "$gw" ]; then
  echo "FAIL gateway (no default route)"
  fail=1
elif ping -c 1 -W 2 "$gw" >/dev/null 2>&1; then
  echo "OK   gateway $gw"
else
  echo "FAIL gateway $gw"
  fail=1
fi

exit "$fail"
