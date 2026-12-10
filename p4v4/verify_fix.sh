#!/usr/bin/env bash
# verify_fix.sh: LAB ONLY. Checks the fixed booking-mini (running via run.sh on 127.0.0.1:5002).
# OLD_KEY is the leaked key; it must no longer work.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
U=http://127.0.0.1:5002; C=(curl -s --noproxy '*' --max-time 3); R=booking-mini; pass=0; fail=0
OLD_KEY=${OLD_KEY:-c2f8d3a91b7e4f60a5d2e8b47c1f9a03}
r() { if [[ $2 == ok ]]; then pass=$((pass+1)); printf 'PASS  %-46s %s\n' "$1" "$3"; else fail=$((fail+1)); printf 'FAIL  %-46s %s\n' "$1" "$3"; fi; }

o=$(cd $R && env -i PATH=/usr/bin:/bin python3 app.py 2>&1 | tail -1)
[[ $o == refusing* ]] && s=ok || s=bad; r "V1 refuses to start without secrets" "$s" "$o"
c=$("${C[@]}" -o /dev/null -w '%{http_code}' "$U/debug/config"); [[ $c == 404 ]] && s=ok || s=bad; r "V2 debug endpoint gone" "$s" "HTTP $c"
ck=$(python3 forge_session.py "$OLD_KEY"); c=$("${C[@]}" -o /dev/null -w '%{http_code}' -b "session=$ck" "$U/admin/reports")
[[ $c == 403 ]] && s=ok || s=bad; r "V3 cookie forged with the leaked key rejected" "$s" "HTTP $c"
jar=$(mktemp); c=$("${C[@]}" -c "$jar" -o /dev/null -w '%{http_code}' -d user=alice -d password=lab-alice "$U/login")
a=$("${C[@]}" -b "$jar" "$U/search?name=Sam%20Rivera"); b=$("${C[@]}" -b "$jar" "$U/search?name=x'%20OR%20'1'='1"); rm -f "$jar"
[[ $c == 200 && $a == *Sam* && $b == "[]" ]] && s=ok || s=bad; r "V4 login works; injection returns nothing" "$s" "login $c · normal ${a//$'\n'/} · injected ${b//$'\n'/}"
p=$(stat -c '%a %U' /etc/booking-mini/secrets.env 2>/dev/null); [[ $p == "600 bookingsvc" ]] && s=ok || s=bad; r "V5 secrets file: 600, app user only" "$s" "$p"
g=$(gitleaks detect --source $R --no-git --no-banner -c gitleaks-examplevet.toml 2>&1 | grep -oE 'no leaks found|leaks found: [0-9]+')
[[ $g == "no leaks found" ]] && s=ok || s=bad; r "V6 working tree: no secrets (incl. caches)" "$s" "$g"
v=$(pip-audit -r $R/requirements.txt --no-deps --disable-pip 2>&1 | grep -oE 'No known vulnerabilities found|Found [0-9]+ known vulnerabilit[a-z]* in [0-9]+ packages?')
[[ $v == No* ]] && s=ok || s=bad; r "V7 dependencies: no known vulnerabilities" "$s" "$v"
h=$(gitleaks detect --source $R --no-banner -c gitleaks-examplevet.toml 2>&1 | grep -oE 'no leaks found|leaks found: [0-9]+')
[[ $h == "no leaks found" ]] && s=ok || s=bad; r "V8 git history: no secrets" "$s" "$h"
echo; echo "$pass passed, $fail failed"; [[ $fail -eq 0 ]]
