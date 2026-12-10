"""gen.py N RATE: append N numbered events to run/events.log at RATE per second (LAB ONLY)."""
import sys, time
n, rate = int(sys.argv[1]), float(sys.argv[2])
with open("/home/student/labs/cybersecurity_engineering/p5v6/run/events.log", "a", buffering=1) as f:
    for i in range(1, n + 1):
        f.write(f'{{"seq": {i}, "ts": {time.time():.3f}, "msg": "lab event"}}\n'); time.sleep(1 / rate)
