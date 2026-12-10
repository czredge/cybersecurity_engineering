#!/usr/bin/env bash
# outage.sh v1|v2 (LAB ONLY): the store goes down for 20 s while 3 logins happen; count what reaches storage, alerts and the case.
set -u; V=${1:?v1 or v2}; L=/home/student/labs/cybersecurity_engineering/p6v2; cd $L
PG="runuser -u postgres -- /usr/lib/postgresql/16/bin/pg_ctl -D $L/pg/data"
kill "$(cat run/processor.pid)"; sleep 1
nohup python3 -u processor.py $V > run/processor-$V.log 2>&1 & echo $! > run/processor.pid; sleep 2
ports=""
$PG stop -m fast >/dev/null; T0=$(date +%s.%N); echo "$(date +%T) store DOWN"
for i in 1 2 3; do p=$((61000 + RANDOM % 4000)); ports="$ports $p"
  echo "$(date -Iseconds) vetsrv01 sshd[4242]: Accepted publickey for vetadmin from 127.0.0.66 port $p ssh2: ED25519 SHA256:labkey" >> sources/auth.log; sleep 5; done
sleep 5; $PG -o "-p 5545 -k /tmp -c listen_addresses=127.0.0.1" -l $L/pg/server.log start >/dev/null; echo "$(date +%T) store UP ($(python3 -c "import time;print(round(time.time()-$T0))") s down)"
sleep 15
for p in $ports; do psql -h 127.0.0.1 -p 5545 -U postgres -Atc "SELECT 'port-$p: ' || coalesce((SELECT 'stored ' || to_char(e.stored_ts,'HH24:MI:SS') || coalesce(' · alert ' || to_char(a.alert_ts,'HH24:MI:SS'), ' · no alert') || coalesce(' · case ' || i.case_id, '')
  FROM events e LEFT JOIN alerts a ON a.event_id=e.id LEFT JOIN case_items i ON i.alert_id=a.id WHERE e.trace='port-$p'), 'NOT STORED')"; done
echo "processor $V log:"; sed 's/^/  /' run/processor-$V.log | tail -6
echo "gateway output lines (collection kept running): $(wc -l < run/gateway.jsonl)"
