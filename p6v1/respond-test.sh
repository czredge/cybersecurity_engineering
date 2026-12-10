#!/usr/bin/env bash
# respond-test.sh v1|v2 (LAB ONLY): alice (a lab account) runs a beacon every 2 s; the playbook contains her; a packet capture,
# independent of the playbook, counts beacon connections before and after. Then release, and check the release.
set -u; V=${1:?v1 or v2}; O=/home/student/labs/cybersecurity_engineering/p6v1/out; cd /home/student/labs/cybersecurity_engineering/p6v1
auditctl -s | grep -q "pid 0" && { auditd; sleep 1; }; auditctl -D >/dev/null
auditctl -a always,exit -F arch=b64 -S connect -F uid=30033 -k net_connect >/dev/null
tcpdump -i any -nn -q -w $O/respond-$V.pcap 'dst host 198.51.100.11 and tcp[tcpflags] & tcp-syn != 0' >/dev/null 2>&1 & TD=$!
runuser -u alice -- sh -c 'while :; do curl --noproxy "*" -s -m 1 -o /dev/null https://198.51.100.11/; sleep 2; done' >/dev/null 2>&1 &
sleep 10; A=$(date +%s.%N)
python3 playbook.py contain alice --version $V --approve > /dev/null
sleep 12; B=$(date +%s.%N)
python3 playbook.py release alice > /dev/null
sleep 8; kill $TD; sleep 1
BEACON=$(ps -u alice -o pid= | head -1)
tcpdump -nn -r $O/respond-$V.pcap 2>/dev/null | awk -v a=$A -v b=$B '
  {split($1,t,":"); s=t[1]*3600+t[2]*60+t[3]; if(!z){z=s}; ts[NR]=s}
  END{}' >/dev/null
python3 - "$O/respond-$V.pcap" "$A" "$B" "$V" <<P
import subprocess, sys, datetime as dt
pcap, a, b, v = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
out = subprocess.run(["tcpdump", "-nn", "-tt", "-r", pcap], capture_output=True, text=True).stdout.splitlines()
ts = [float(l.split()[0]) for l in out if l.strip()]
before = sum(1 for t in ts if t < a); during = sum(1 for t in ts if a <= t < b); after = sum(1 for t in ts if t >= b)
print(f"playbook {v}: beacon SYNs seen by the capture  before {before} · contained (12 s) {during} · after release {after}")
P
au=$(ausearch -k net_connect -i 2>/dev/null | grep -c "laddr=198.51.100.11")
echo "auditd connect records by alice → 198.51.100.11 (whole test): $au"
echo "alice processes still running: $(ps -u alice -o pid= | wc -l)"
for p in $(ps -u alice -o pid=); do kill $p; done; auditctl -D >/dev/null
