#!/usr/bin/env python3
"""detect.py: detection + case management. Every 5 s: UC1 'privileged login not via the bastion' -> alert -> case.
One open case per user: new alerts for the same user are added to it, not opened as new cases.
v2: alert + case in one transaction (v1 crashed between them and left an alert with no case), and a heartbeat file so a dead detector is visible."""
import time, psycopg
DSN = "host=127.0.0.1 port=5545 user=postgres dbname=postgres connect_timeout=2"
BASTION = "127.0.0.9"
while True:
    try:
        with psycopg.connect(DSN, autocommit=True) as c:
            pending = c.execute("""SELECT e.id, e.user_name, host(e.source_ip) FROM events e LEFT JOIN alerts a ON a.event_id = e.id
                    WHERE a.id IS NULL AND e.user_privileged AND e.source_ip <> %s::inet ORDER BY e.id""", (BASTION,)).fetchall()
            for eid, user, ip in pending:
              with c.transaction():
                aid = c.execute("INSERT INTO alerts (rule, event_id) VALUES ('UC1 privileged login not via bastion', %s) RETURNING id", (eid,)).fetchone()[0]
                case = c.execute("SELECT id FROM cases WHERE entity = %s AND status = 'open'", (user,)).fetchone()
                cid = case[0] if case else c.execute("INSERT INTO cases (title, entity) VALUES (%s, %s) RETURNING id", (f"{user}: login not via bastion", user)).fetchone()[0]
                c.execute("INSERT INTO case_items (case_id, alert_id, note) VALUES (%s, %s, %s)", (cid, aid, f"{user} from {ip}"))
                print(f"alert {aid} -> case {cid} ({user} from {ip})", flush=True)
        open("run/detect.heartbeat", "w").write(str(time.time()))
    except psycopg.Error as e:              # v1 caught only OperationalError: a missing table at startup killed it, silently
        print(f"{time.strftime('%H:%M:%S')} detect: store not usable, retrying: {type(e).__name__}: {str(e).splitlines()[0][:60]}", flush=True)
    time.sleep(5)
