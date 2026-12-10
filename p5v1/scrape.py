"""scrape.py: scrape the portal's /metrics every 5 s (as Prometheus would) and append the two series to metrics.txt."""
import time, urllib.request, sys
out = open(sys.argv[1], "a", buffering=1)
while True:
    try:
        body = urllib.request.urlopen("http://127.0.0.1:5002/metrics", timeout=2).read().decode()
        fails = next((l.split()[-1] for l in body.splitlines() if l.startswith("portal_login_failures_total ")), "0")
        reqs = sum(float(l.split()[-1]) for l in body.splitlines() if l.startswith("portal_http_requests_total{") and 'path="/metrics"' not in l)
        out.write(f"{time.strftime('%H:%M:%S')} portal_login_failures_total={float(fails):.0f} portal_http_requests_total={reqs:.0f}\n")
    except Exception as e: out.write(f"{time.strftime('%H:%M:%S')} scrape failed: {e}\n")
    time.sleep(5)
