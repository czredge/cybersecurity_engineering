#!/usr/bin/env bash
# baseline.sh SECONDS (LAB ONLY): normal activity, to measure what the collection plan costs when nothing is wrong.
set -u
L=/home/student/labs/cybersecurity_engineering/p5v2; end=$(( $(date +%s) + ${1:-120} )); n=0
while [ "$(date +%s)" -lt $end ]; do
  runuser -u vetsvc -- dig +short @127.0.0.2 booking.examplevet.example >/dev/null          # the app resolves its DB host
  runuser -u bob -- cat /srv/lab-share/records/f$(( n % 6 + 1 )).txt >/dev/null              # front desk opens a record
  if [ $(( n % 6 )) -eq 0 ]; then
    runuser -u vetsvc -- dig +short @127.0.0.2 updates.example >/dev/null
    RESTIC_PASSWORD=lab-only-restic restic -q -r $L/repo snapshots >/dev/null                # monitoring checks the backups
    ssh -q -i $L/keys/admin -p 2222 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -b 127.0.0.9 vetadmin@127.0.0.1 true   # admin via the bastion
    python3 -c "
import boto3; kw=dict(endpoint_url='http://127.0.0.1:4566',region_name='eu-west-2',aws_access_key_id='AKIDLABEXAMPLE0002',aws_secret_access_key='lab')
boto3.client('s3',**kw).put_object(Bucket='examplevet-trail',Key='backups/n$n',Body=b'x')" 2>/dev/null                     # nightly-style backup upload
  fi
  n=$((n+1)); sleep 5
done; echo "baseline: $n cycles"
