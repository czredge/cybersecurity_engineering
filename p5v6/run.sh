#!/usr/bin/env bash
# run.sh NAME AGENT_CONFIG RESTART_AGENT(yes|no) (LAB ONLY): 1200 events at 20/s; the gateway is down from t=15 s to t=45 s.
# With RESTART_AGENT=yes the agent is also stopped and restarted during the outage (a reboot or an upgrade).
set -u
L=/home/student/labs/cybersecurity_engineering/p5v6; cd $L; NAME=$1; CFG=$2; RA=$3; R=$L/run; rm -rf $R; mkdir -p $R
log() { echo "$(date +%H:%M:%S) $*" | tee -a $R/timeline.txt; }
startgw() { (nohup bin/otelcol-contrib --config gateway.yaml >> $R/gateway.log 2>&1 & echo $! > $R/gw.pid); }
startag() { (nohup bin/otelcol-contrib --config $CFG >> $R/agent.log 2>&1 & echo $! > $R/ag.pid); }
startgw; sleep 2; startag; sleep 2
log "start: 1200 events at 20/s"; (python3 gen.py 1200 20 &); T0=$(date +%s)
sleep 15; kill $(cat $R/gw.pid); log "gateway DOWN"
if [ $RA = yes ]; then sleep 10; kill $(cat $R/ag.pid); log "agent stopped (as in a reboot)"; sleep 5; startag; log "agent started again"; sleep 15
else sleep 30; fi
startgw; log "gateway UP"; BACK=$(date +%s)
# wait for recovery: poll the destination until all 1200 have arrived, or 120 s pass
while :; do n=$(python3 check.py $R 1200 | grep -o 'delivered [0-9]*' | cut -d' ' -f2); E=$(( $(date +%s) - BACK ))
  [ "$n" = 1200 ] && { log "all 1200 delivered, $E s after the gateway came back"; break; }
  [ $E -ge 120 ] && { log "gave up waiting: $n delivered after 120 s"; break; }; sleep 2; done
curl -s 127.0.0.1:8899/metrics | grep -E '^otelcol_exporter_(sent|send_failed|enqueue_failed)_log_records' | sed "s/{.*}//" > $R/agent-metrics.txt
kill $(cat $R/ag.pid) $(cat $R/gw.pid); sleep 2
log "done"; python3 check.py $R 1200 | tee $R/result.txt
grep -hoE '"(error|msg)":"[^"]*"|Exporting failed[^{]*|Dropping data[^{]*|no more retries left[^{]*' $R/agent.log | sort | uniq -c | sort -rn | head -5 > $R/agent-errors.txt
mkdir -p results/$NAME && cp $R/timeline.txt $R/result.txt $R/agent-metrics.txt $R/agent-errors.txt $R/agent.log results/$NAME/
