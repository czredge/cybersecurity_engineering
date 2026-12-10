#!/usr/bin/env bash
# C11 prototype (LAB): run DET-007 every 30 s over the live cloud recording; print each new alert with the time it was raised.
REC=/home/student/labs/cybersecurity_engineering/p5v2/col/cloud_recording.jsonl; DET=/home/student/labs/cybersecurity_engineering/p8v8/detections/det_cloud_trail.py; seen=0
while true; do
  n=$(python3 $DET $REC | grep -c '^ALERT'); if [ "$n" -gt "$seen" ]; then python3 $DET $REC | grep '^ALERT' | tail -n $((n - seen)) | sed "s/^/$(date -u +%FT%TZ) raised: /"; seen=$n; fi
  sleep 30
done
