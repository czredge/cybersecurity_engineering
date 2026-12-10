#!/usr/bin/env bash
# DET-019 watchdog (LAB): pages if the pipeline's heartbeat is older than 90 s. It must run OUTSIDE the pipeline: in production on another host,
# from that host's scheduler. Here: a loop every 20 s, standing in for that. One page per outage.
cd "$(dirname "$0")"; down=0
while true; do
  age=$(( $(date +%s) - $(date -d "$(cat state/heartbeat 2>/dev/null || echo 1970-01-01)" +%s) ))
  if [ $age -gt 90 ] && [ $down = 0 ]; then echo "$(date -u +%FT%TZ) PAGE DET-019 B0 all → Security on-call + IT supplier · detection pipeline heartbeat ${age} s old · playbook: restart the pipeline; treat the gap as unmonitored" >> out/pager.log; down=1; fi
  [ $age -le 90 ] && down=0
  sleep 20
done
