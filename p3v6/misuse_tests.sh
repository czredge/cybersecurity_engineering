#!/usr/bin/env bash
# misuse_tests.sh: turn threat-model misuse cases into tests against the lab booking app.
# Usage: ./misuse_tests.sh [base_url]     (default http://127.0.0.1:5001). Lab only.
set -uo pipefail
base=${1:-http://127.0.0.1:5001}
jar=$(mktemp); trap 'rm -f "$jar"' EXIT
c() { curl --noproxy '*' -sS -b "$jar" -c "$jar" "$@"; }
pass=0; fail=0
check() { if [[ $2 == *"$3"* ]]; then echo "FAIL  $1"; echo "      got: $2"; ((fail++)); else echo "PASS  $1"; ((pass++)); fi; }

# M1 (Information disclosure / Elevation): a client reads another client's appointment
c -H 'Content-Type: application/json' -d '{"email":"alex@example.com","password":"biscuit-2026"}' "$base/login" >/dev/null
check "M1 Alex can't read Sam's appointment A502" "$(c "$base/api/appointments/A502")" '"pet":"Miso (cat)"'

# M2 (Information disclosure): login errors reveal which emails have accounts
a=$(c -H 'Content-Type: application/json' -d '{"email":"nobody@example.com","password":"x"}' "$base/login")
b=$(c -H 'Content-Type: application/json' -d '{"email":"sam@example.com","password":"x"}' "$base/login")
if [[ $a == "$b" ]]; then echo "PASS  M2 same error for unknown and known emails"; ((pass++)); else echo "FAIL  M2 login errors differ"; echo "      unknown: $a"; echo "      known:   $b"; ((fail++)); fi

# M3 (Spoofing): unlimited password guessing
last=""
for i in $(seq 1 8); do last=$(c -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' -d "{\"email\":\"sam@example.com\",\"password\":\"guess$i\"}" "$base/login"); done
if [[ $last == 429 ]]; then echo "PASS  M3 guessing is limited (attempt 8: HTTP $last)"; ((pass++)); else echo "FAIL  M3 8 wrong guesses, still HTTP $last"; ((fail++)); fi

# M4 (Repudiation): a cancellation leaves no record of who did it
c -X DELETE "$base/api/appointments/A501" >/dev/null
log=$(c "$base/admin/audit")
if [[ $log == *'"appt":"A501"'* && $log == *'"client":"C1001"'* ]]; then echo "PASS  M4 cancellation recorded with the client"; ((pass++)); else echo "FAIL  M4 cancellation not recorded (audit: $log)"; ((fail++)); fi

echo "passed=$pass failed=$fail"
[[ $fail -eq 0 ]]
