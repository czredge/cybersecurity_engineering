#!/usr/bin/env bash
# step.sh NAME (LAB ONLY): load steps 50 → 200 → 800 lines/s, 30 s each, then 40 s of quiet to watch recovery. Monitor throughout.
set -u; N=${1:?name}; cd /home/student/labs/cybersecurity_engineering/p6v6
python3 -u monitor.py ${MON:-140} out/$N.csv > out/$N-monitor.log 2>&1 & M=$!
sleep 4
for r in ${RATES:-50 200 800}; do python3 loadgen.py $r ${SECS:-30} >> out/$N-load.log; done
wait $M; tail -3 out/$N-load.log; echo "monitor → out/$N.csv"
