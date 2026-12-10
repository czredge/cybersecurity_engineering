#!/usr/bin/env bash
# start.sh default|plan (LAB ONLY): start the lab services with default logging, or with the collection plan applied.
set -u
L=/home/student/labs/cybersecurity_engineering/p5v2; M=${1:?default or plan}; C=$L/col; mkdir -p $C
# sshd: default LogLevel INFO in both modes (auth logging is on by default; the plan only adds VERBOSE)
LV=INFO; [ $M = plan ] && LV=VERBOSE
/usr/sbin/sshd -f $L/sshd_config -o LogLevel=$LV -E $C/sshd.log
# dnsmasq: by default logs only startup; the plan adds query logging
if [ $M = plan ]; then dnsmasq -C $L/dnsmasq.conf --log-queries=extra --log-facility=$C/dns.log
else dnsmasq -C $L/dnsmasq.conf --log-facility=$C/dns.log; fi
# auditd: running in both modes; default = no rules
auditctl -D >/dev/null; auditctl -s | grep -q "pid 0" && { auditd; sleep 1; }
if [ $M = plan ]; then
  auditctl -w /usr/bin/restic -p x -k backup_tool                     # UC2: backup tool runs, with arguments
  auditctl -a always,exit -F arch=b64 -S openat -F dir=/srv/lab-share -F perm=r -F 'uid>=1000' -k share_read   # UC3
fi
# nftables: egress allow-list for the service account; the plan logs what it drops
nft delete table inet labcol 2>/dev/null
LOG=""; [ $M = plan ] && LOG='log prefix "EGRESS-DENY " level info'
nft -f - <<N
table inet labcol {
  chain out {
    type filter hook output priority 0; policy accept;
    meta skuid "vetsvc" ct state new ip daddr != { 127.0.0.0/8, 203.0.113.80 } $LOG drop
  }
}
N
sysctl -qw net.netfilter.nf_log_all_netns=1 2>/dev/null
# cloud API (moto) with or without the request recorder (lab stand-in for CloudTrail)
if [ $M = plan ]; then (MOTO_ENABLE_RECORDING=True MOTO_RECORDER_FILEPATH=$C/cloud_recording.jsonl nohup moto_server -H 127.0.0.1 -p 4566 > $C/moto.log 2>&1 &)
else (nohup moto_server -H 127.0.0.1 -p 4566 > $C/moto.log 2>&1 &); fi
sleep 3; [ $M = plan ] && curl -s -X POST http://127.0.0.1:4566/moto-api/recorder/start-recording >/dev/null
echo "started ($M)"

# CR-1 (P7-V4): DET-001 cron locations
auditctl -w /etc/crontab -p wa -k cron_file
auditctl -w /etc/cron.d -p wa -k cron_file
auditctl -w /etc/cron.hourly -p wa -k cron_file
auditctl -w /etc/cron.daily -p wa -k cron_file
auditctl -w /etc/cron.weekly -p wa -k cron_file
auditctl -w /etc/cron.monthly -p wa -k cron_file
auditctl -w /var/spool/cron -p wa -k cron_file
