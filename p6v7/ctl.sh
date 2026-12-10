#!/usr/bin/env bash
# ctl.sh start|stop|start-gw a|stop-gw a (LAB ONLY): processes are tracked by PID files in run/; never pkill -f.
set -u; cd /home/student/labs/cybersecurity_engineering/p6v7; B=/home/student/labs/cybersecurity_engineering/p5v3/bin/otelcol-contrib; G=${GWCONF:-gateway}
up() { nohup $B --config $2 > run/$1.log 2>&1 & echo $! > run/$1.pid; }
down() { [ -f run/$1.pid ] && kill "$(cat run/$1.pid)" 2>/dev/null; rm -f run/$1.pid; }
case $1 in
start) touch run/site1.log run/site2.log; up gw-a $G-a.yaml; up gw-b $G-b.yaml; sleep 1
       haproxy -D -f haproxy.cfg -p run/haproxy.pid; sleep 1; up agent-1 agent-1.yaml; up agent-2 agent-2.yaml; sleep 2; echo started;;
stop)  for p in agent-1 agent-2 gw-a gw-b; do down $p; done; [ -f run/haproxy.pid ] && kill "$(cat run/haproxy.pid)"; rm -f run/haproxy.pid; echo stopped;;
start-gw) up gw-$2 $G-$2.yaml; echo "gw-$2 started";;
stop-gw)  down gw-$2; echo "gw-$2 stopped";;
esac
