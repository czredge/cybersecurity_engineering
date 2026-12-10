#!/usr/bin/env bash
# Acceptance test for T-01 (recurring, weekly): no cloud secret keys in any user's home directory.
# The course's lab files (~/labs/cybersecurity_engineering) are skipped: they hold deliberate fake examples.
F=0; n=0
for h in /home/*; do
  n=$((n + 1))
  hits=$(timeout 20 grep -rls --exclude-dir=cybersecurity_engineering "aws_secret_access_key" "$h" 2>/dev/null)
  [ -n "$hits" ] && { echo "FAIL cloud key file: $hits"; F=1; }
done
[ $F = 0 ] && echo "PASS no cloud keys in $n lab home directories"
exit $F
