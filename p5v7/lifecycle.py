"""lifecycle.py plan|apply [--now ISO] (LAB ONLY): retention for daily partitions.
A partition is deleted only when its whole day is older than the stream's retention, and never if a legal hold covers it."""
import argparse, json, re, psycopg
from datetime import date, datetime, timedelta, timezone
DSN = "host=127.0.0.1 port=5544 user=postgres dbname=postgres"
P = json.load(open("/home/student/labs/cybersecurity_engineering/p5v7/lifecycle.json"))

def partitions(c, s):
    rows = c.execute(f"SELECT inhrelid::regclass::text FROM pg_inherits WHERE inhparent = '{s}'::regclass").fetchall()
    return sorted((date(*map(int, re.search(r"(\d{4})_(\d\d)_(\d\d)$", r[0]).groups())), r[0]) for r in rows)

def held(day):
    return [h["id"] for h in P["legal_holds"] if date.fromisoformat(h["from"]) <= day <= date.fromisoformat(h["to"])]

def plan(c, now):
    out = []
    for s, pol in P["streams"].items():
        cutoff = now - timedelta(days=pol["retention_days"])
        for day, name in partitions(c, s):
            end = datetime(day.year, day.month, day.day, tzinfo=timezone.utc) + timedelta(days=1)
            if end <= cutoff:
                out.append((s, name, day, "HOLD " + ",".join(held(day)) if held(day) else "delete"))
    return out

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("mode", choices=["plan", "apply"]); a.add_argument("--now"); x = a.parse_args()
    now = datetime.fromisoformat(x.now) if x.now else datetime.now(timezone.utc)
    with psycopg.connect(DSN, autocommit=True) as c:
        p = plan(c, now)
        for s in P["streams"]:
            mine = [r for r in p if r[0] == s]; dl = [r for r in mine if r[3] == "delete"]
            kept = len(partitions(c, s)) - len(dl)
            rng = f"{dl[0][2]} … {dl[-1][2]}" if dl else "—"
            print(f"{s:<10} retention {P['streams'][s]['retention_days']:>3} d · delete {len(dl):>3} partitions ({rng}) · on hold {len(mine) - len(dl)} · keep {kept}")
        if x.mode == "apply":
            freed = 0
            for s, name, day, act in p:
                if act != "delete": continue
                freed += c.execute(f"SELECT pg_total_relation_size('{name}')").fetchone()[0]
                c.execute(f"DROP TABLE {name}")
            print(f"applied: dropped {sum(1 for r in p if r[3] == 'delete')} partitions, freed {freed / 1e6:.1f} MB")
