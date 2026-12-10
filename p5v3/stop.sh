#!/usr/bin/env bash
# stop.sh (LAB ONLY): stop everything by PID (never pkill -f: it can match your own shell)
L=/home/student/labs/cybersecurity_engineering/p5v3
for f in sshd nginx dnsmasq rsyslog; do [ -f $L/state/$f.pid ] && kill "$(cat $L/state/$f.pid)" 2>/dev/null; done
for p in $(pgrep -f "$L/(bin/otelcol-contrib|api_pull.py|restic_snapshots.py)|bin/otelcol-contrib --config|python3 (api_pull|restic_snapshots).py"); do kill $p 2>/dev/null; done
for p in $(ss -ltnp | grep ':4566' | grep -o 'pid=[0-9]*' | cut -d= -f2); do kill $p; done
auditctl -D >/dev/null; sleep 1; echo stopped
