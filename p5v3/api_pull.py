"""api_pull.py (LAB ONLY): API-pull collector for cloud audit. Polls the cloud API's request recording every 10 s,
keeps a checkpoint so nothing is sent twice, and ships one record per API call. (moto's recorder stands in for CloudTrail.)"""
import json, os, time, urllib.request
from datetime import datetime, timezone
from otlp_send import send
CK = "/home/student/labs/cybersecurity_engineering/p5v3/state/api_pull.checkpoint"
RES = {"host.name": "aws-account-lab", "host.role": "cloud", "collector.method": "api-pull", "collector.name": "api_pull.py", "event.dataset": "cloud.audit"}
while True:
    try:
        raw = urllib.request.urlopen("http://127.0.0.1:4566/moto-api/recorder/download-recording", timeout=5).read().decode()
        calls = [json.loads(l) for l in raw.splitlines() if l.strip()]
        done = int(open(CK).read()) if os.path.exists(CK) else 0
        new = calls[done:]
        recs = []
        for c in new:
            h = c["headers"]; t = datetime.strptime(h["X-Amz-Date"], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            action = h.get("X-Amz-Target", "").split(".")[-1] or f'{c["method"]} {c["url"].split("4566")[-1]}'
            key = h.get("Authorization", "").split("Credential=")[-1].split("/")[0]
            recs.append({"_time_ns": int(t.timestamp() * 1e9), "_body": f"{action} by {key}", "event.action": action, "cloud.access_key_id": key,
                         "user_agent.original": h.get("User-Agent", "")[:40]})
        if recs: send(RES, recs)
        open(CK, "w").write(str(len(calls)))           # checkpoint only after the send succeeded
    except Exception as e: print(f"{time.strftime('%H:%M:%S')} poll failed: {e}", flush=True)
    time.sleep(10)
