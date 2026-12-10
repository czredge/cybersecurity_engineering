#!/usr/bin/env bash
# Acceptance test for T-02/T-03/T-04: each new detection fires on the INC-0043 data and stays quiet on the benign set.
cd "$(dirname "$0")/.."; F=0
chk() { local got; got=$($1 | tail -1 | grep -oE '[0-9]+ alert'); got=${got% alert}; if [ "$got" = "$2" ]; then echo "PASS $3: $got alert(s)"; else echo "FAIL $3: $got alert(s), expected $2"; F=1; fi; }
chk "python3 detections/det_cloud_trail.py data/incident/cloud_recording.jsonl" 1 "DET-007 incident"
chk "python3 detections/det_cloud_trail.py data/benign/cloud_recording.jsonl" 0 "DET-007 benign (trail restarts, key rotation)"
chk "python3 detections/det_ssh_source.py data/incident/sshd.log context/admin-sources.txt" 2 "DET-008 incident"
chk "python3 detections/det_ssh_source.py data/benign/sshd.log context/admin-sources.txt" 0 "DET-008 benign (admin from .10)"
chk "python3 detections/det_dns_hex.py data/incident/dns.log" 1 "DET-009 incident"
chk "python3 detections/det_dns_hex.py data/benign/dns.log" 0 "DET-009 benign (booking lookups)"
exit $F
