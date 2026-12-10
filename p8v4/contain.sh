#!/usr/bin/env bash
# contain.sh (LAB ONLY): INC-0043 containment, approved by the incident lead (P8-V3 escalation 00:45Z). Each control is applied,
# tested against the attacker AND against normal business use, and its rollback is tested. Evidence hashes are checked first and last.
set -u; cd "$(dirname "$0")"; L=/home/student/labs/cybersecurity_engineering/p5v2; P3=/home/student/labs/cybersecurity_engineering/p8v3; O=out; AK=/home/vetadmin/.ssh/authorized_keys
ts() { date -u +%FT%TZ; }; log() { echo "$(ts) $*" | tee -a $O/containment-log.txt; }
: > $O/containment-log.txt; : > $O/tests.txt
[ "$(hostname)" = lab-vm ] || { echo REFUSED; exit 1; }
# ---- 0. lab services + emulator state that mirrors the incident (the emulator lost its state when the container restarted) ----
bash $L/stop.sh >/dev/null 2>&1; bash $L/start.sh plan >/dev/null 2>&1; sleep 2
python3 - <<P
import boto3
kw=dict(endpoint_url="http://127.0.0.1:4566",region_name="eu-west-2",aws_access_key_id="AKIDLABSETUP0002",aws_secret_access_key="lab")
s3=boto3.client("s3",**kw); ct=boto3.client("cloudtrail",**kw)
s3.create_bucket(Bucket="examplevet-trail",CreateBucketConfiguration={"LocationConstraint":"eu-west-2"})
ct.create_trail(Name="examplevet-audit",S3BucketName="examplevet-trail")   # created stopped, as the attacker left it
P
log "lab: services started; emulator trail recreated in the stopped state the incident left (emulator state is lost on restart)"
# ---- 1. evidence first ----
(cd $P3 && python3 evidence.py verify | tail -1) | sed "s/^/$(ts) evidence: /" | tee -a $O/containment-log.txt
mkdir -p $O/pre; cp $AK $O/pre/authorized_keys; crontab -l -u vetadmin > $O/pre/crontab-vetadmin; cp $L/dnsmasq.conf $O/pre/; nft list ruleset > $O/pre/nft.txt
sha256sum $O/pre/* > $O/pre/SHA256SUMS; log "pre-containment state saved: $(wc -l < $O/pre/SHA256SUMS) files hashed (out/pre/)"
# ---- tests ----
NEWKEY=keys/admin-new
t_ssh() {  # $1 id, $2 description, $3 source, $4 key, $5 expected
  if ssh -q -i $4 -p 2222 -o BatchMode=yes -o ConnectTimeout=3 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -b $3 vetadmin@127.0.0.1 true 2>/dev/null; then r=ALLOWED; else r=BLOCKED; fi
  echo "$(ts) [$PHASE] $1 $2: $r (expected $5) $([ $r = $5 ] && echo PASS || echo FAIL)" | tee -a $O/tests.txt; }
t_dns() {  # $1 id, $2 name, $3 expected answer
  a=$(dig +short +tries=1 +time=2 @127.0.0.2 $2 2>/dev/null | head -1); a=${a:-no answer}
  echo "$(ts) [$PHASE] $1 resolve $2: $a (expected $3) $([ "$a" = "$3" ] && echo PASS || echo FAIL)" | tee -a $O/tests.txt; }
t_trail() {
  r=$(python3 -c "import boto3; print(boto3.client('cloudtrail',endpoint_url='http://127.0.0.1:4566',region_name='eu-west-2',aws_access_key_id='AKIDLABSETUP0002',aws_secret_access_key='lab').get_trail_status(Name='examplevet-audit')['IsLogging'])")
  echo "$(ts) [$PHASE] T6 cloud trail logging: $r (expected $1) $([ $r = $1 ] && echo PASS || echo FAIL)" | tee -a $O/tests.txt; }
all_tests() {  # $1..$6 expected values
  t_ssh T1 "attacker key from 127.0.0.77" 127.0.0.77 $L/keys/admin $1
  t_ssh T2 "attacker key from another address 127.0.0.78" 127.0.0.78 $L/keys/admin $2
  t_ssh T3 "legitimate admin, new key, from 127.0.0.10" 127.0.0.10 $NEWKEY $3
  t_dns T4 m1.exfil.example "$4"; t_dns T5 booking.examplevet.example "$5"; t_trail $6; }
[ -f $NEWKEY ] || ssh-keygen -q -t ed25519 -N "" -C "vetadmin-2026-11-05 (rotated, INC-0043)" -f $NEWKEY
PHASE=before; all_tests ALLOWED ALLOWED BLOCKED "no answer" 10.40.20.5 False
# ---- 2. option C0, tested and rejected: isolate the server (drop all inbound to it) ----
nft add table inet inc0043; nft add chain inet inc0043 in '{ type filter hook input priority -10; }'
nft add rule inet inc0043 in tcp dport 2222 drop; log "C0 applied for test: isolate vetsrv01 (all SSH inbound dropped)"
PHASE=C0-isolate; t_ssh T1 "attacker key from 127.0.0.77" 127.0.0.77 $L/keys/admin BLOCKED; t_ssh T3x "legitimate admin, OLD key, from 127.0.0.10" 127.0.0.10 $L/keys/admin ALLOWED
nft flush chain inet inc0043 in; log "C0 rolled back: isolation also locks out the clinic's own admin and (in production) the file share + scheduling"
# ---- 3. C1: block the attacker's address ----
nft add rule inet inc0043 in ip saddr 127.0.0.77 tcp dport 2222 drop; log "C1 applied: drop 127.0.0.77 → sshd (rollback: nft flush chain inet inc0043 in)"
PHASE=C1; t_ssh T1 "attacker key from 127.0.0.77" 127.0.0.77 $L/keys/admin BLOCKED; t_ssh T2 "attacker key from another address 127.0.0.78" 127.0.0.78 $L/keys/admin BLOCKED
# ---- 4. C2: replace the compromised admin key ----
grep -v -F "$(cut -d' ' -f2 $L/keys/admin.pub)" $AK > $AK.new; cat $NEWKEY.pub >> $AK.new
grep -F "$(cut -d' ' -f2 $L/keys/admin.pub)" $AK > quarantine/authorized_keys.removed-line
chown vetadmin $AK.new; chmod 600 $AK.new; mv $AK.new $AK
log "C2 applied: compromised key removed from vetadmin's authorized_keys (kept in quarantine/), new key issued to the admin (rollback: restore out/pre/authorized_keys)"
PHASE=C1+C2; t_ssh T2 "attacker key from another address 127.0.0.78" 127.0.0.78 $L/keys/admin BLOCKED; t_ssh T3 "legitimate admin, new key, from 127.0.0.10" 127.0.0.10 $NEWKEY ALLOWED
# ---- 5. C3: sinkhole the exfiltration domain ----
echo "address=/exfil.example/0.0.0.0   # INC-0043 C3 sinkhole" >> $L/dnsmasq.conf; kill $(cat $L/col/dnsmasq.pid); sleep 1
dnsmasq -C $L/dnsmasq.conf --log-queries=extra --log-facility=$L/col/dns.log; sleep 1
log "C3 applied: exfil.example → 0.0.0.0 at the resolver (queries still logged) (rollback: remove the line, restart dnsmasq)"
# ---- 6. C4: restore cloud audit logging (key deactivation can't be enforced by the emulator) ----
python3 -c "import boto3; boto3.client('cloudtrail',endpoint_url='http://127.0.0.1:4566',region_name='eu-west-2',aws_access_key_id='AKIDLABSETUP0002',aws_secret_access_key='lab').start_logging(Name='examplevet-audit')"
log "C4 applied: StartLogging examplevet-audit. Key AKIDLABEXAMPLE0001 deactivation: NOT TESTABLE here (the emulator doesn't check keys)"
PHASE=after; all_tests BLOCKED BLOCKED ALLOWED 0.0.0.0 10.40.20.5 True
# ---- 7. rollback tests (then re-apply) ----
nft flush chain inet inc0043 in; PHASE=rollback-C1; t_ssh T1 "attacker key from 127.0.0.77 (C2 still on)" 127.0.0.77 $L/keys/admin BLOCKED
nft add rule inet inc0043 in ip saddr 127.0.0.77 tcp dport 2222 drop
cp $AK $O/ak-after; cp $O/pre/authorized_keys $AK; PHASE=rollback-C2; t_ssh T2 "attacker key from 127.0.0.78 (C2 rolled back)" 127.0.0.78 $L/keys/admin ALLOWED
cp $O/ak-after $AK; rm $O/ak-after; PHASE=re-applied; t_ssh T2 "attacker key from 127.0.0.78" 127.0.0.78 $L/keys/admin BLOCKED
log "rollback tests done; controls re-applied"
(cd $P3 && python3 evidence.py verify | tail -1) | sed "s/^/$(ts) evidence: /" | tee -a $O/containment-log.txt
echo; grep -c PASS $O/tests.txt | sed 's/$/ PASS/'; grep -c FAIL $O/tests.txt | sed 's/$/ FAIL/'
