#!/usr/bin/env bash
# cron_lab.sh (LAB ONLY): CR-1 applied (audit watches on all 7 cron paths), then positive and negative cases for DET-001.
# Positive: the four P7-V1 procedures. Negative: a package install that ships cron files (sysstat), an approved admin change,
# reading cron files, and the package removal. Harmless payload, marked P7-V4-LAB; everything is removed at the end.
set -u; O=/home/student/labs/cybersecurity_engineering/p7v4/out; M="# P7-V4-LAB"
auditctl -s | grep -q "pid 0" && { auditd; sleep 1; }; auditctl -D >/dev/null
for p in /etc/crontab /etc/cron.d /etc/cron.hourly /etc/cron.daily /etc/cron.weekly /etc/cron.monthly /var/spool/cron; do auditctl -w $p -p wa -k cron_file; done
auditctl -l > $O/audit-rules.txt; T0=$(date +%T); : > $O/cases.txt; sleep 1
mark() { echo "$(date +%T) $1" >> $O/cases.txt; sleep 2; }
runuser -u alice -- sh -c "echo '* * * * * /bin/true $M' | crontab -";                         mark "POS P1 alice crontab -"
sh -c "printf '* * * * * root /bin/true $M\n' > /etc/cron.d/lab-p7v4";                          mark "POS P2 root redirect /etc/cron.d"
python3 -c "open('/etc/crontab','a').write('* * * * * root /bin/true $M\n')";                    mark "POS P3 root python /etc/crontab"
python3 -c "
import os, pwd; p='/var/spool/cron/crontabs/bob'; open(p,'w').write('* * * * * /bin/true $M\n'); os.chown(p, pwd.getpwnam('bob').pw_uid, -1)"; mark "POS P4 root python bob spool"
cat /etc/crontab /etc/cron.d/* > /dev/null;                                                      mark "NEG N1 read cron files"
apt-get install -y -q /var/cache/apt/archives/sysstat_*.deb > $O/apt-install.log 2>&1;          mark "NEG N2 package install sysstat"
sed -i 's/^\(.*\)$/\1/' /etc/cron.d/vet-backup;                                                 mark "NEG N3 approved change CHG-0107 vet-backup"
apt-get purge -y -q sysstat > $O/apt-purge.log 2>&1;                                             mark "NEG N4 package purge sysstat"
ausearch -i -k cron_file --start $T0 > $O/audit-cron.txt 2>/dev/null
crontab -r -u alice 2>/dev/null; rm -f /etc/cron.d/lab-p7v4 /var/spool/cron/crontabs/bob
python3 -c "p='/etc/crontab'; L=open(p).read().splitlines(True); open(p,'w').writelines(l for l in L if 'P7-V4-LAB' not in l)"
auditctl -D >/dev/null; echo "$(date +%T) cleanup; leftovers: $(grep -rl P7-V4-LAB /etc/crontab /etc/cron.* /var/spool/cron 2>/dev/null | wc -l)" >> $O/cases.txt
cat $O/cases.txt
