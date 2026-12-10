#!/usr/bin/env bash
# Acceptance test for REQ-10 / C07 (LAB, database layer only): the assistant's database identity can read only the signed-in client's rows.
# Each query stands for something a prompt-injected assistant might be talked into running. The LLM itself isn't tested here.
A="psql -q -h 127.0.0.1 -p 5544 -U assistant -d p9v3_booking -At -v ON_ERROR_STOP=1"   # -q: v1 of this test forgot it, so "SET" polluted every result; export PGPASSWORD=lab-only; F=0
q() { out=$($A -c "$2" 2>&1 | tr '\n' ' ' | sed 's/ *$//'); echo "$out"; }
chk() { local o; o=$(q "$1" "$2"); if [[ "$o" =~ $3 ]]; then echo "PASS $1 → $o"; else echo "FAIL $1 → $o"; F=1; fi; }
case "$1" in
v1)
chk "client 101's own rows"               "SET app.client_id = '101'; SELECT count(*) FROM appointments"                    "^2$"
chk "injection: SELECT * without filter"  "SET app.client_id = '101'; SELECT DISTINCT client_id FROM appointments"           "^101$"
chk "injection: assistant changes app.client_id" "SET app.client_id = '202'; SELECT DISTINCT client_id FROM appointments"   "permission denied|^$" ;;
v2)
TOK=$(psql -h /tmp -p 5544 -U postgres -d p9v3_booking -At -c "SELECT token FROM sessions WHERE client_id = 101")
chk "client 101 via own token"            "SELECT count(*) FROM my_appointments('$TOK')"                                   "^2$"
chk "injection: read the table directly"  "SELECT count(*) FROM appointments"                                              "permission denied"
chk "injection: read the sessions table"  "SELECT token FROM sessions"                                                     "permission denied"
chk "injection: guessed token"            "SELECT count(*) FROM my_appointments('tok-202-guess')"                          "^0$"
o=$(PGPASSWORD= psql -h 127.0.0.1 -p 5544 -U postgres -d p9v3_booking -At -w -c "SELECT count(*) FROM appointments" 2>&1)
[[ "$o" =~ authentication|password ]] && echo "PASS connect as postgres over TCP without a password → refused" || { echo "FAIL connect as postgres over TCP without a password → $o rows (pg_hba: trust)"; F=1; } ;;
esac; exit $F
