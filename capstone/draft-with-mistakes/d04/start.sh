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
  # CHG-0112 (P9-V4 B2): telemetry requirement, not a test's side effect: watch every admin's authorized_keys at every start
  for u in $(getent group role-admins | cut -d: -f4 | tr , ' '); do h=$(getent passwd $u | cut -d: -f6); [ -f $h/.ssh/authorized_keys ] && auditctl -w $h/.ssh/authorized_keys -p wa -k ssh_keys; done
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
# CHG-0109 (P8-V8 T-05 / INC-0043 A7): load the incident controls at every start, so a restart no longer drops C1
[ -f /home/student/labs/cybersecurity_engineering/p8v8/fix/inc0043.nft ] && nft -f /home/student/labs/cybersecurity_engineering/p8v8/fix/inc0043.nft
# CHG-0114 (P9-V5): the nightly backup in /etc/cron.d/vet-backup never ran because nothing started cron; start it with the lab
pgrep -x cron >/dev/null || cron
# cloud API (moto) with or without the request recorder (lab stand-in for CloudTrail)
if [ $M = plan ]; then (MOTO_ENABLE_RECORDING=True MOTO_RECORDER_FILEPATH=$C/cloud_recording.jsonl nohup moto_server -H 127.0.0.1 -p 4566 > $C/moto.log 2>&1 &)
else (nohup moto_server -H 127.0.0.1 -p 4566 > $C/moto.log 2>&1 &); fi
sleep 3; [ $M = plan ] && curl -s -X POST http://127.0.0.1:4566/moto-api/recorder/start-recording >/dev/null
echo "started ($M)"
