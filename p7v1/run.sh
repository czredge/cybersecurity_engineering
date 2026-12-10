#!/usr/bin/env bash
# run.sh (LAB ONLY): one technique, T1053.003 Scheduled Task/Job: Cron, done four ways (procedures).
# Payload is harmless (/bin/true, marked P7-V1-LAB) and every change is removed at the end.
# Evidence: auditd (file writes to cron locations, crontab executions) and before/after hashes of the cron locations.
set -u; O=/home/student/labs/cybersecurity_engineering/p7v1/out; mkdir -p $O; M="# P7-V1-LAB"
auditctl -s | grep -q "pid 0" && { auditd; sleep 1; }
auditctl -D >/dev/null
auditctl -w /etc/crontab -p wa -k cron_file
auditctl -w /etc/cron.d -p wa -k cron_file
auditctl -w /var/spool/cron -p wa -k cron_file
auditctl -a always,exit -F arch=b64 -S execve -F path=/usr/bin/crontab -k crontab_exec
snap() { find /etc/crontab /etc/cron.d /var/spool/cron -type f 2>/dev/null | sort | xargs sha256sum 2>/dev/null; }
snap > $O/hashes-before.txt; T0=$(date +%T); echo "start $T0" > $O/steps.txt; sleep 1
# P1: a user's crontab through the crontab tool (what most tutorials show)
runuser -u alice -- sh -c "echo '* * * * * /bin/true $M' | crontab -"; echo "$(date +%T) P1 alice: crontab -" >> $O/steps.txt; sleep 1
# P2: root drops a file into /etc/cron.d with a shell redirect
sh -c "printf '* * * * * root /bin/true $M\n' > /etc/cron.d/lab-p7v1"; echo "$(date +%T) P2 root: file in /etc/cron.d" >> $O/steps.txt; sleep 1
# P3: root appends to /etc/crontab from Python (no shell tools, no crontab)
python3 -c "open('/etc/crontab','a').write('* * * * * root /bin/true $M\n')"; echo "$(date +%T) P3 root: python appends /etc/crontab" >> $O/steps.txt; sleep 1
# P4: root writes bob's spool file directly, bypassing the crontab tool
python3 -c "
import os, pwd; p='/var/spool/cron/crontabs/bob'; open(p,'w').write('* * * * * /bin/true $M\n')
os.chown(p, pwd.getpwnam('bob').pw_uid, -1); os.chmod(p, 0o600)"; echo "$(date +%T) P4 root: python writes bob's spool file" >> $O/steps.txt; sleep 1
snap > $O/hashes-after.txt
ausearch -i -k cron_file -k crontab_exec --start $T0 > $O/audit.txt 2>/dev/null
# cleanup: remove every lab change
crontab -r -u alice 2>/dev/null; rm -f /etc/cron.d/lab-p7v1 /var/spool/cron/crontabs/bob
python3 -c "
p='/etc/crontab'; L=open(p).read().splitlines(True); open(p,'w').writelines(l for l in L if 'P7-V1-LAB' not in l)"
snap > $O/hashes-cleanup.txt; auditctl -D >/dev/null
echo "$(date +%T) cleanup done; leftovers: $(grep -rl P7-V1-LAB /etc/crontab /etc/cron.d /var/spool/cron 2>/dev/null | wc -l)" >> $O/steps.txt
cat $O/steps.txt
