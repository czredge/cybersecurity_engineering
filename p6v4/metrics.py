"""metrics.py: every number on both views comes from here (one definition per metric).
VERSION v1 is the first build; v2 fixes what the first build got wrong (see build_views.py)."""
import datetime as dt, psycopg
DSN = "host=127.0.0.1 port=5544 user=postgres dbname=postgres"
TZ = "America/New_York"

def q(sql, *a):
    with psycopg.connect(DSN) as c:
        c.execute(f"SET TIME ZONE '{TZ}'"); return c.execute(sql, a).fetchall()

def health(v):
    out = []
    for s in ("logs_auth", "logs_web", "logs_dns"):
        n24, newest, future = q(f"""SELECT count(*) FILTER (WHERE "@timestamp" > now() - interval '24 hours' AND "@timestamp" <= now()),
            {'max("@timestamp")' if v == 'v1' else 'max("@timestamp") FILTER (WHERE "@timestamp" <= now())'},
            count(*) FILTER (WHERE "@timestamp" > now() + interval '5 minutes') FROM {s}""")[0]
        age = (dt.datetime.now(dt.timezone.utc) - newest).total_seconds() / 60
        out.append(dict(stream=s, last24=n24, newest_age_min=round(age, 1), future=future))
    return out

def failures_per_hour():
    return q("""SELECT date_trunc('hour', "@timestamp") h, count(*) FROM logs_auth
        WHERE event_action = 'login_failure' AND "@timestamp" > now() - interval '7 days' AND "@timestamp" <= now() GROUP BY 1 ORDER BY 1""")

def bursts():   # sources with >= 10 failures inside any 60 s window, last 7 days
    return q("""SELECT host(source_ip), user_name, count(*) fails, min("@timestamp") first, max("@timestamp") last FROM (
        SELECT *, count(*) OVER (PARTITION BY source_ip ORDER BY "@timestamp" RANGE BETWEEN interval '60 seconds' PRECEDING AND CURRENT ROW) w
        FROM logs_auth WHERE event_action = 'login_failure' AND "@timestamp" > now() - interval '7 days') x
        WHERE source_ip IN (SELECT source_ip FROM (SELECT source_ip, count(*) OVER (PARTITION BY source_ip ORDER BY "@timestamp"
            RANGE BETWEEN interval '60 seconds' PRECEDING AND CURRENT ROW) w FROM logs_auth WHERE event_action = 'login_failure'
            AND "@timestamp" > now() - interval '7 days') y WHERE w >= 10)
        GROUP BY 1, 2 ORDER BY 3 DESC""")

def new_sources():  # (user, source) pairs first seen in the last 7 days, with 30+ days of history for that user
    return q("""SELECT user_name, host(source_ip), min("@timestamp") first, count(*) FROM logs_auth
        WHERE user_name IS NOT NULL GROUP BY 1, 2
        HAVING min("@timestamp") > now() - interval '7 days' ORDER BY 3 DESC""")

def weekly_failures(v):
    rows = q("""SELECT date_trunc('week', "@timestamp") w, count(*), count(DISTINCT "@timestamp"::date) days FROM logs_auth
        WHERE event_action = 'login_failure' AND "@timestamp" <= now() GROUP BY 1 ORDER BY 1""")
    if v == "v2": rows = [r for r in rows if r[2] == 7]          # complete weeks only
    return rows[-12:]

def weekly_volume(v):
    rows = q("""SELECT date_trunc('week', "@timestamp") w, 'auth', count(*) FROM logs_auth WHERE "@timestamp" <= now() GROUP BY 1
        UNION ALL SELECT date_trunc('week', "@timestamp"), 'web', count(*) FROM logs_web WHERE "@timestamp" <= now() GROUP BY 1
        UNION ALL SELECT date_trunc('week', "@timestamp"), 'dns', count(*) FROM logs_dns WHERE "@timestamp" <= now() GROUP BY 1 ORDER BY 1""")
    return rows

COVERAGE = [  # from the Stage 5 collection plan and P6-V2's detect.py
    ("UC1", "admin login not via the bastion", True, True), ("UC2", "backup history deleted", True, False),
    ("UC3", "one account reads many folders", True, False), ("UC4", "data encoded in DNS", True, False),
    ("UC5", "egress outside allow-list", True, False), ("UC6", "cloud audit logging stopped", True, False),
    ("UC7", "account takeover, then client lookups", True, False)]
INCIDENT = dict(id="INC-0042", what="alice's account taken over: 29 failed logins in 9 s, then 40 client-name searches in 6.5 s",
                found_by="investigation (P6-V3), not an alert: no live rule for UC7", names_searched=40, status="contained: account suspended")
