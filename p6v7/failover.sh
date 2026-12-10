#!/usr/bin/env bash
# failover.sh NAME (LAB ONLY): 1,000 lines/s per site for 90 s. gw-a is stopped at 20 s and started again at 50 s. Monitor 110 s.
set -u; N=${1:?name}; cd /home/student/labs/cybersecurity_engineering/p6v7
bash ctl.sh stop >/dev/null 2>&1; rm -rf run/*; bash ctl.sh start; echo "$(date +%T) platform started" > out/$N-events.log
python3 -u monitor.py 110 out/$N.csv > out/$N-monitor.log 2>&1 & M=$!
echo "$(date +%T) load start" >> out/$N-events.log; python3 loadgen.py 1000 90 > out/$N-load.log & L=$!
sleep 20; bash ctl.sh stop-gw a; echo "$(date +%T) gw-a stopped" >> out/$N-events.log
sleep 30; bash ctl.sh start-gw a; echo "$(date +%T) gw-a started" >> out/$N-events.log
wait $L; wait $M; sleep 3
cat out/$N-load.log; python3 reconcile.py | tee out/$N-reconcile.txt
cp run/agent-1.log out/$N-agent-1.log; cp run/agent-2.log out/$N-agent-2.log
bash ctl.sh stop
rm -rf out/$N-run; mkdir -p out/$N-run; cp run/*.log out/$N-run/ 2>/dev/null; true
