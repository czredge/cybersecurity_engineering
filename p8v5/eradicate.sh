#!/usr/bin/env bash
# eradicate.sh (LAB ONLY): INC-0043 eradication and recovery under change record CHG-0108. Verify-first, then remove persistence,
# rotate exposed credentials, restore services and logging, then verify the state with the attacker's own steps and the business checks.
set -u; cd "$(dirname "$0")"; L=/home/student/labs/cybersecurity_engineering/p5v2; P3=/home/student/labs/cybersecurity_engineering/p8v3; P4=/home/student/labs/cybersecurity_engineering/p8v4; O=out
ts() { date -u +%FT%TZ; }; log() { echo "$(ts) $*" | tee -a $O/recovery-log.txt; }
: > $O/recovery-log.txt; : > $O/verify.txt; [ "$(hostname)" = lab-vm ] || { echo REFUSED; exit 1; }
START=$(ts); END=$(date -u -d "+1 hour" +%FT%TZ)
printf 'id,path,start,end\nCHG-0108,/var/spool/cron/crontabs/vetadmin,%s,%s\n' "$(date -d $START +%FT%T%:z)" "$(date -d $END +%FT%T%:z)" > change_records.csv
log "CHG-0108 opened for eradication: vetadmin crontab, $START → $END"
(cd $P3 && python3 evidence.py verify | tail -1) | sed "s/^/$(ts) evidence: /" | tee -a $O/recovery-log.txt
bash $L/stop.sh >/dev/null 2>&1; bash $L/start.sh plan >/dev/null 2>&1; sleep 2
for p in /etc/crontab /etc/cron.d /var/spool/cron; do auditctl -w $p -p wa -k cron_file; done
log "lab services started (sshd, dnsmasq, nft egress table, auditd + cron watches, cloud emulator)"
# ---- 0. are the containment controls still in place? (the container restarted since P8-V4) ----
if nft list table inet inc0043 >/dev/null 2>&1; then log "C1 address block: present"; else log "C1 address block: MISSING (nft rules don't survive a container restart) → re-applied"; \
  nft add table inet inc0043; nft add chain inet inc0043 in '{ type filter hook input priority -10; }'; nft add rule inet inc0043 in ip saddr 127.0.0.77 tcp dport 2222 drop; fi
grep -q "exfil.example/0.0.0.0" $L/dnsmasq.conf && log "C3 sinkhole: present (config file persists)" || log "C3 sinkhole: MISSING"
grep -qF "$(cut -d' ' -f2 $L/keys/admin.pub)" /home/vetadmin/.ssh/authorized_keys && log "C2 key replacement: MISSING" || log "C2 key replacement: present"
# ---- 1. remove persistence ----
crontab -l -u vetadmin > quarantine/crontab-vetadmin.txt; sha256sum quarantine/crontab-vetadmin.txt >> quarantine/SHA256SUMS
crontab -r -u vetadmin; log "beacon removed: vetadmin crontab saved to quarantine/ (sha256 recorded), then crontab -r"
# ---- 2. rotate the exposed cloud key: move it out of the home directory, issue a new one, store it root-only ----
mv /home/vetadmin/.aws/credentials quarantine/vetadmin-aws-credentials; sha256sum quarantine/vetadmin-aws-credentials >> quarantine/SHA256SUMS
python3 - <<P
import boto3, os
kw=dict(endpoint_url="http://127.0.0.1:4566",region_name="eu-west-2",aws_access_key_id="AKIDLABSETUP0002",aws_secret_access_key="lab")
iam=boto3.client("iam",**kw); iam.create_user(UserName="backup-svc"); k=iam.create_access_key(UserName="backup-svc")["AccessKey"]
os.makedirs("/etc/examplevet",exist_ok=True); p="/etc/examplevet/backup-svc.key"
open(p,"w").write(f"aws_access_key_id = {k['AccessKeyId']}\naws_secret_access_key = {k['SecretAccessKey']}\n"); os.chmod(p,0o600)
print("new key id", k["AccessKeyId"][:8] + "…", "stored root-only at", p)
P
log "cloud key: old file quarantined; new key for IAM user backup-svc stored root-only (/etc/examplevet, 0600). Old key AKIDLABEXAMPLE0001: deactivation NOT TESTABLE in the emulator"
# ---- 3. restore cloud logging (the emulator lost its state at restart) ----
python3 - <<P
import boto3
kw=dict(endpoint_url="http://127.0.0.1:4566",region_name="eu-west-2",aws_access_key_id="AKIDLABSETUP0002",aws_secret_access_key="lab")
s3=boto3.client("s3",**kw); ct=boto3.client("cloudtrail",**kw)
s3.create_bucket(Bucket="examplevet-trail",CreateBucketConfiguration={"LocationConstraint":"eu-west-2"})
ct.create_trail(Name="examplevet-audit",S3BucketName="examplevet-trail"); ct.start_logging(Name="examplevet-audit")
P
log "cloud audit trail restored and logging (emulator state rebuilt after restart)"
# ---- 4. verify ----
NEW=$P4/keys/admin-new
v() { echo "$(ts) $1: $2 (required $3) $([ "$2" = "$3" ] && echo PASS || echo FAIL)" | tee -a $O/verify.txt; }
s() { ssh -q -i $1 -p 2222 -o BatchMode=yes -o ConnectTimeout=3 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -b $2 vetadmin@127.0.0.1 "$3" 2>/dev/null; }
s $L/keys/admin 127.0.0.77 true && r=ALLOWED || r=BLOCKED; v "V1 attacker: old key from 127.0.0.77" $r BLOCKED
s $L/keys/admin 127.0.0.78 true && r=ALLOWED || r=BLOCKED; v "V2 attacker: old key from 127.0.0.78" $r BLOCKED
s $NEW 127.0.0.10 true && r=ALLOWED || r=BLOCKED; v "V3 business: admin with the new key" $r ALLOWED
r=$(s $NEW 127.0.0.10 "test -e ~/.aws/credentials && echo present || echo absent"); v "V4 attacker step S3: ~vetadmin/.aws/credentials" "${r:-error}" absent
r=$(s $NEW 127.0.0.10 "crontab -l 2>&1 | grep -c P8-V2-SIM"); v "V5 attacker step S4: beacon lines in vetadmin's crontab" "${r:-error}" 0
r=$(dig +short +tries=1 +time=2 @127.0.0.2 m1.exfil.example); v "V6 attacker step S5: m1.exfil.example" "${r:-no answer}" 0.0.0.0
r=$(dig +short +tries=1 +time=2 @127.0.0.2 booking.examplevet.example); v "V7 business: booking.examplevet.example" "${r:-no answer}" 10.40.20.5
r=$(python3 -c "import boto3; print(boto3.client('cloudtrail',endpoint_url='http://127.0.0.1:4566',region_name='eu-west-2',aws_access_key_id='AKIDLABSETUP0002',aws_secret_access_key='lab').get_trail_status(Name='examplevet-audit')['IsLogging'])"); v "V8 cloud audit trail logging" $r True
r=$(stat -c %a /etc/examplevet/backup-svc.key); v "V9 new cloud key stored root-only (mode)" $r 600
nft list table inet inc0043 >/dev/null 2>&1 && r=present || r=missing; v "V10 C1 address block in the ruleset" $r present
python3 sweep.py 2026-11-04T20:59:50Z > $O/sweep-after.txt; r=$(grep -c "^  IOC" $O/sweep-after.txt); v "V11 indicator hits in persistence files" $r 0
r=$(grep -o "[0-9]* unexplained" $O/sweep-after.txt | cut -d' ' -f1); v "V12 unexplained persistence changes" $r 0
ausearch -i -k cron_file --start $(date -d $START +"%m/%d/%y %H:%M:%S") > $O/audit-cron-eradication.txt 2>/dev/null
python3 parse_audit.py $O/audit-cron-eradication.txt $O/cron-events-eradication.jsonl > /dev/null
r=$(python3 r1.py $O/cron-events-eradication.jsonl $O/r1-with-chg.json | tail -1); v "V13 DET-001 on our own crontab -r, with CHG-0108" "$r" "0 alerts"
cp change_records.csv ${TMPDIR:-/tmp}/chg.csv; head -1 change_records.csv > ${TMPDIR:-/tmp}/nochg.csv
r=$(python3 -c "
import sys; sys.argv=['r1']; exec(open('r1.py').read().split('if __name__')[0]); print(len(detect('$O/cron-events-eradication.jsonl','${TMPDIR:-/tmp}/nochg.csv')), 'alerts')")
v "V14 DET-001 still sees the change without a change record" "$r" "1 alerts"
(cd $P3 && python3 evidence.py verify | tail -1) | sed "s/^/$(ts) evidence: /" | tee -a $O/recovery-log.txt
log "verification: $(grep -c PASS $O/verify.txt) PASS · $(grep -c FAIL $O/verify.txt) FAIL"
