#!/usr/bin/env bash
# stop.sh (LAB ONLY): stop the lab services by PID; never pkill -f (it can match your own shell)
L=/home/student/labs/cybersecurity_engineering/p5v2
for f in $L/col/sshd.pid $L/col/dnsmasq.pid; do [ -f $f ] && kill "$(cat $f)" 2>/dev/null; done
for p in $(ss -ltnp | grep ':4566' | grep -o 'pid=[0-9]*' | cut -d= -f2); do kill $p; done
auditctl -D >/dev/null; nft delete table inet labcol 2>/dev/null; sleep 1; echo stopped
