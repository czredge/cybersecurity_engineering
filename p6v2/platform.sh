#!/usr/bin/env bash
# platform.sh start [v1|v2] | stop (LAB ONLY): start/stop every component; PIDs in run/*.pid, killed by PID only.
set -u; L=/home/student/labs/cybersecurity_engineering/p6v2; cd $L; B=/home/student/labs/cybersecurity_engineering/p5v3/bin/otelcol-contrib
PG="runuser -u postgres -- /usr/lib/postgresql/16/bin/pg_ctl -D $L/pg/data"
case ${1:?start or stop} in
start)
  $PG status >/dev/null 2>&1 || $PG -o "-p 5545 -k /tmp -c listen_addresses=127.0.0.1" -l $L/pg/server.log start >/dev/null
  touch sources/auth.log
  nohup $B --config gateway.yaml > run/gateway.log 2>&1 & echo $! > run/gateway.pid
  sleep 1; nohup $B --config agent.yaml > run/agent.log 2>&1 & echo $! > run/agent.pid
  nohup python3 -u processor.py ${2:-v2} > run/processor.log 2>&1 & echo $! > run/processor.pid
  nohup python3 -u detect.py > run/detect.log 2>&1 & echo $! > run/detect.pid
  nohup python3 -u search_api.py > run/search.log 2>&1 & echo $! > run/search.pid
  sleep 3; echo "platform started";;
stop)
  for c in search detect processor agent gateway; do [ -f run/$c.pid ] && kill "$(cat run/$c.pid)" 2>/dev/null; rm -f run/$c.pid; done
  $PG stop -m fast >/dev/null 2>&1; echo "platform stopped";;
esac
