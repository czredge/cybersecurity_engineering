#!/usr/bin/env bash
# run.sh NAME AGENT_CONFIG POLICY(none|v1|v2) (LAB ONLY): 180 s of simulated sources with faults, through agent → gateway; then health.py.
set -u
L=/home/student/labs/cybersecurity_engineering/p5v8; cd $L; R=$L/run; rm -rf $R; mkdir -p $R/src
(nohup bin/otelcol-contrib --config gateway.yaml > $R/gateway.log 2>&1 & echo $! > $R/gw.pid); sleep 2
(nohup bin/otelcol-contrib --config $2 > $R/agent.log 2>&1 & echo $! > $R/ag.pid); sleep 2
python3 sources.py 180; sleep 8
curl -s 127.0.0.1:8898/metrics | grep -E "^otelcol_processor_(filter_)?(logs_)?filtered|^otelcol_processor_filter_logs" > $R/agent-metrics.txt
kill $(cat $R/ag.pid) $(cat $R/gw.pid); sleep 2
mkdir -p results/$1 && python3 health.py $R results/$1 $3; cp $R/agent-metrics.txt results/$1/
