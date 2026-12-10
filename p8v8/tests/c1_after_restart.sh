#!/usr/bin/env bash
# Acceptance test for T-05 (A7): after a restart, C1 is present without anyone re-applying it, and it actually blocks.
# Lab restart = stop the services and remove all nft state (what a container restart does), then the normal start script.
L=/home/student/labs/cybersecurity_engineering/p5v2; K=/home/student/labs/cybersecurity_engineering/p5v2/keys/admin; F=0
bash $L/stop.sh >/dev/null 2>&1; nft flush ruleset
bash $L/start.sh plan >/dev/null 2>&1
if nft list table inet inc0043 2>/dev/null | grep -q "127.0.0.77"; then echo "PASS C1 present after restart"; else echo "FAIL C1 missing after restart"; F=1; fi
n=$(nft list table inet inc0043 2>/dev/null | grep -c "127.0.0.77"); [ "$n" = 1 ] && echo "PASS exactly one C1 rule" || { echo "FAIL $n C1 rules"; F=1; }
bash $L/start.sh plan >/dev/null 2>&1   # second start: reload must not duplicate
n=$(nft list table inet inc0043 2>/dev/null | grep -c "127.0.0.77"); [ "$n" = 1 ] && echo "PASS still one rule after a second start" || { echo "FAIL $n rules after second start"; F=1; }
timeout 5 bash -c "</dev/tcp/127.0.0.1/2222" 2>/dev/null && echo "PASS sshd reachable from the admin side (127.0.0.1)" || { echo "FAIL sshd not reachable"; F=1; }
# from .77 the TCP connect must time out (dropped), not be refused or answered
if python3 -c "
import socket,sys; s=socket.socket(); s.bind(('127.0.0.77',0)); s.settimeout(3)
try: s.connect(('127.0.0.1',2222)); sys.exit(1)
except socket.timeout: sys.exit(0)
except Exception: sys.exit(1)"; then echo "PASS connection from 127.0.0.77 dropped"; else echo "FAIL 127.0.0.77 not dropped"; F=1; fi
exit $F
