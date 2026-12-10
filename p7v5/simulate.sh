#!/usr/bin/env bash
# simulate.sh (LAB ONLY): authorised simulation for DET-001 under sim-plan.yaml. Refuses to run outside the plan.
set -u; cd "$(dirname "$0")"; O=out; M="# P7-V5-LAB"; PLAN=sim-plan.yaml
# ---- preflight: authorisation, scope, window ----
grep -q '^status: approved' $PLAN || { echo "REFUSED: plan not approved"; exit 1; }
grep -q "hosts: \[$(hostname)\]" $PLAN || { echo "REFUSED: host $(hostname) not in scope"; exit 1; }
now=$(date +%s); s=$(date -d "$(grep -o 'start: "[^"]*' $PLAN | cut -d'"' -f2)" +%s); e=$(date -d "$(grep -o 'end: "[^"]*' $PLAN | cut -d'"' -f2)" +%s)
[ $now -ge $s ] && [ $now -le $e ] || { echo "REFUSED: outside the approved window"; exit 1; }
echo "preflight ok: SIM-2026-011 approved · host $(hostname) in scope · inside window"
rules() { auditctl -D >/dev/null; for p in /etc/crontab /etc/cron.d /etc/cron.hourly /etc/cron.daily /etc/cron.weekly /etc/cron.monthly /var/spool/cron; do auditctl -w $p -p wa -k cron_file; done; }
apid() { auditctl -s | awk '/^pid/{print $2}'; }
health() { echo "rules=$(auditctl -l | grep -c -- '-k cron_file') auditd_pid=$(apid)"; }
[ "$(apid)" = 0 ] && { auditd; sleep 1; }; rules; T0=$(date +%T); : > $O/cases.txt; sleep 1
mark() { h=$(health); echo "$(date +%T) $1 | $h" >> $O/cases.txt; sleep 2; }
# ---- regression: P7-V1 procedures ----
runuser -u alice -- sh -c "echo '* * * * * /bin/true $M' | crontab -";                        mark "POS P1 alice crontab -"
sh -c "printf '* * * * * root /bin/true $M\n' > /etc/cron.d/lab-p7v5";                         mark "POS P2 root redirect /etc/cron.d"
python3 -c "open('/etc/crontab','a').write('* * * * * root /bin/true $M\n')";                   mark "POS P3 root python /etc/crontab"
python3 -c "
import os, pwd; p='/var/spool/cron/crontabs/bob'; open(p,'w').write('* * * * * /bin/true $M\n'); os.chown(p, pwd.getpwnam('bob').pw_uid, -1)"; mark "POS P4 root python bob spool"
# ---- new variants ----
printf '* * * * * root /bin/true %s\n' "$M" > /tmp/lab-p7v5-mv; mv /tmp/lab-p7v5-mv /etc/cron.d/lab-p7v5-mv;   mark "POS P5 mv from /tmp into /etc/cron.d"
printf '#!/bin/sh\n/bin/true %s\n' "$M" > /tmp/lab-p7v5-hourly; install -m 755 /tmp/lab-p7v5-hourly /etc/cron.hourly/lab-p7v5; mark "POS P6 install script into cron.hourly"
printf '* * * * * root /bin/true %s\n' "$M" > /tmp/lab-p7v5-ln; ln /tmp/lab-p7v5-ln /etc/cron.d/lab-p7v5-ln;    mark "POS P7 hard link into /etc/cron.d"
printf '* * * * * root /bin/true %s\n' "$M" > /tmp/lab-p7v5-sym; ln -s /tmp/lab-p7v5-sym /etc/cron.d/lab-p7v5-sym; mark "POS P8 symlink into /etc/cron.d"
sed -i 's/^\(.*\)$/\1/' /etc/cron.d/vet-backup;                                                mark "POS P9 CHG-0107 change outside its window"
# ---- negatives ----
cat /etc/crontab /etc/cron.d/* > /dev/null; runuser -u alice -- crontab -l > /dev/null;        mark "NEG N1 read cron files + crontab -l"
touch /etc/cron.d/vet-backup;                                                                  mark "NEG N2 touch (timestamp only)"
echo "$M" > /tmp/lab-p7v5-notcron; rm -f /tmp/lab-p7v5-notcron;                               mark "NEG N3 write outside cron paths"
# ---- missing telemetry (should alert, but the evidence can't arrive) ----
auditctl -D >/dev/null
sh -c "printf '* * * * * root /bin/true $M\n' > /etc/cron.d/lab-p7v5-m1";                      mark "POS M1 P2 again, audit rules removed"
rules; kill $(apid); sleep 1
sh -c "printf '* * * * * root /bin/true $M\n' > /etc/cron.d/lab-p7v5-m2";                      mark "POS M2 P2 again, auditd stopped"
auditd; sleep 2;                                                                                echo "$(date +%T) auditd restarted | $(health)" >> $O/cases.txt
ausearch -i -k cron_file --start $T0 > $O/audit-cron.txt 2>/dev/null
# ---- cleanup ----
crontab -r -u alice 2>/dev/null
rm -f /etc/cron.d/lab-p7v5 /etc/cron.d/lab-p7v5-* /etc/cron.hourly/lab-p7v5 /var/spool/cron/crontabs/bob /tmp/lab-p7v5-*
python3 -c "p='/etc/crontab'; L=open(p).read().splitlines(True); open(p,'w').writelines(l for l in L if 'P7-V5-LAB' not in l)"
auditctl -D >/dev/null
echo "$(date +%T) cleanup; leftovers: $(grep -rl P7-V5-LAB /etc/crontab /etc/cron.* /var/spool/cron 2>/dev/null | wc -l) · symlinks: $(find /etc/cron.d -type l | wc -l)" >> $O/cases.txt
cat $O/cases.txt
