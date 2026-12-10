#!/usr/bin/env bash
# start.sh [AGENT_USER] (LAB ONLY): start the sources, the gateway, two agents, rsyslog and the custom collectors.
set -u
L=/home/student/labs/cybersecurity_engineering/p5v3; AU=${1:-otelcol}; cd $L
# --- sources
/usr/sbin/sshd -f /home/student/labs/cybersecurity_engineering/p5v2/sshd_config -o Port=2223 -o PidFile=$L/state/sshd.pid -E $L/srv/sshd.log
sleep 1; setfacl -m u:otelcol:r $L/srv/sshd.log    # least privilege: the agent may read this one log
nginx -c $L/nginx.conf
dnsmasq -C $L/dnsmasq.conf
auditctl -s | grep -q "pid 0" && { auditd; sleep 1; }
auditctl -D >/dev/null; auditctl -a always,exit -F arch=b64 -S execve -F uid=$(id -u bob) -k endpoint_exec
(MOTO_ENABLE_RECORDING=True MOTO_RECORDER_FILEPATH=$L/state/moto_rec.jsonl nohup moto_server -H 127.0.0.1 -p 4566 > $L/state/moto.log 2>&1 &)
sleep 3; curl -s -X POST http://127.0.0.1:4566/moto-api/recorder/start-recording >/dev/null
# --- collection
(nohup bin/otelcol-contrib --config gateway.yaml > state/gateway.log 2>&1 &); sleep 2
chown -R $AU state/server state/endpoint 2>/dev/null
(nohup runuser -u $AU -- bin/otelcol-contrib --config agent-server.yaml > state/agent-server.log 2>&1 &)
(nohup runuser -u $AU -- bin/otelcol-contrib --config agent-endpoint.yaml > state/agent-endpoint.log 2>&1 &)
rsyslogd -f $L/rsyslog-router.conf -i $L/state/rsyslog.pid
(nohup python3 api_pull.py > state/api_pull.log 2>&1 &)
(nohup python3 restic_snapshots.py > state/restic_snapshots.log 2>&1 &)
sleep 3; echo "started (agents run as $AU)"
