#!/usr/bin/env bash
# run.sh (LAB ONLY): run the P5-V2 test chain once and capture it from four vantage points:
#   endpoint (auditd), network (packet capture), logs/API (sshd log, cloud audit), and the egress firewall.
set -u
P=/home/student/labs/cybersecurity_engineering/p5v2; O=/home/student/labs/cybersecurity_engineering/p6v1/out; mkdir -p $O
bash $P/stop.sh >/dev/null 2>&1; : > $P/col/sshd.log; : > $P/col/dns.log; rm -f $P/col/cloud_recording.jsonl
bash $P/start.sh plan
# endpoint vantage: also record outbound connect() by people's accounts (the EDR-style network view)
auditctl -a always,exit -F arch=b64 -S connect -F 'uid>=30000' -F success!=99 -k net_connect >/dev/null
# network vantage: what crosses an interface (a sensor sees packets, not users or processes)
tcpdump -i any -nn -q -w $O/capture.pcap 'not port 4566 and (port 53 or port 2222 or net 198.51.100.0/24)' >/dev/null 2>&1 &
TD=$!; sleep 2
T0=$(date +%s); echo $T0 > $O/t0
bash $P/tests.sh
# extra: the same egress attempt by a person's account, which the allow-list doesn't cover (only vetsvc is restricted)
runuser -u alice -- curl --noproxy "*" -s -m 2 -o /dev/null https://198.51.100.11/ ; true
sleep 3; kill $TD; sleep 1
cp $P/col/sshd.log $O/sshd.log; cp $P/col/cloud_recording.jsonl $O/cloud_recording.jsonl 2>/dev/null
ausearch -i --start $(date -d @$T0 +%H:%M:%S) > $O/audit.txt 2>/dev/null
dmesg 2>/dev/null | grep EGRESS-DENY | tail -5 > $O/egress-deny.txt
tcpdump -nn -r $O/capture.pcap 2>/dev/null > $O/capture.txt
bash $P/stop.sh
echo "captured: $(wc -l < $O/audit.txt) audit lines, $(wc -l < $O/capture.txt) packets, $(wc -l < $O/egress-deny.txt) firewall drops"
