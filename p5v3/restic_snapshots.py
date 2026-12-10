"""restic_snapshots.py (LAB ONLY): custom collector for a tool with no integration. Every 15 s, records how many backup
snapshots exist (restic snapshots --json). A drop in the count is evidence for 'backup history deleted' (T1490)."""
import json, os, subprocess, time
from otlp_send import send
RES = {"host.name": "vetsrv01", "host.role": "server", "collector.method": "custom", "collector.name": "restic_snapshots.py", "event.dataset": "restic.inventory"}
env = dict(os.environ, RESTIC_PASSWORD="lab-only-restic")
while True:
    try:
        # --no-lock: a read-only listing must never hold a lock that could block a real backup or prune
        out = subprocess.run(["restic", "--no-lock", "-r", "/home/student/labs/cybersecurity_engineering/p5v3/repo", "snapshots", "--json"], capture_output=True, text=True, env=env, timeout=30)
        snaps = json.loads(out.stdout or "[]")
        send(RES, [{"_body": f"restic repository has {len(snaps)} snapshot(s)", "restic.snapshot_count": len(snaps),
                    "restic.newest": max((s["time"][:19] for s in snaps), default="none")}])
    except Exception as e: print(f"{time.strftime('%H:%M:%S')} collect failed: {e}", flush=True)
    time.sleep(15)
