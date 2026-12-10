# P5-V1 worksheet — Identify the evidence an investigation requires (LAB ONLY)

Everything runs on 127.0.0.1 with fictional clients (555-01xx numbers). Loopback source addresses play the actors: **127.0.0.10** = the front-desk PC (bob), **127.0.0.50** = the attacker.

## Setup (Ubuntu/Debian; tested with nginx 1.24, Python 3.12)

```bash
sudo apt-get install -y nginx curl
python3 -m venv venv && venv/bin/pip install flask==3.1.3 opentelemetry-sdk opentelemetry-instrumentation-flask prometheus_client
# edit the paths in nginx.conf / nginx-v2.conf (they point at /home/student/labs/cybersecurity_engineering/p5v1/run and run2)
```

Run version 1:

```bash
mkdir -p run/tmp && (cd run && TELEMETRY_DIR=. ../venv/bin/python ../portal.py > app.log 2>&1 &)
nginx -c "$PWD/nginx.conf"
venv/bin/python scrape.py run/metrics.txt &
sleep 6 && ./scenario.sh && sleep 7
python3 investigate.py run
```

Stop everything **by PID** (`kill $(cat run/nginx.pid)`, then the portal and scraper PIDs from `ss -ltnp` / `pgrep -f scrape.py`). Don't use `pkill -f python`: it can kill your own shell.

## 1. The ticket

> Client Tom Patel received a phishing text that named his pet. Was client data accessed without authorization?

Write 3–6 questions an investigator must answer. (The video used: password guessing? which account? from where? what was read? one actor?)

## 2. The matrix (version 1)

For each question × source (`events.jsonl`, `access.log`, `app.log`, `spans.jsonl`, `metrics.txt`), mark **yes / partial / no / WRONG** and give the line that proves it. *WRONG* means a confident answer that's false.

| Question | events | access.log | app.log | spans | metrics |
|---|---|---|---|---|---|
| | | | | | |

## 3. Evidence requirements

For each gap, write a requirement: *what field, in which source, so that which question can be answered*. Watch out for:

- the address the app sees behind a proxy, and who you trust to tell you the real one;
- a key that joins sources (request ID, session ID, trace ID);
- user identity on data access, not only on login;
- clocks and time zones; anything that will make parsing harder.

## 4. Version 2

Run the same steps with `portal_v2.py`, `nginx-v2.conf` and `run2/`, then `python3 investigate_v2.py run2`. Does every question get a *yes* from evidence rather than assumption? Which requirement did each answer depend on?

## 5. Cost

Compare file sizes in `run/` and `run2/` (`outputs/volume.txt` has the video's). Which source is biggest? Does that source answer a question nothing else answers? Write one sentence: keep, sample, shorten, or drop, and why.

## 6. One more question

Add a question the ticket could raise (e.g. *did the attacker export data some other way?*, *was alice's password reused elsewhere?*). Which source would answer it? If none, what would you collect?
