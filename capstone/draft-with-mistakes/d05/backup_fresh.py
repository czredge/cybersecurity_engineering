#!/usr/bin/env python3
"""backup_fresh.py: DET-018 (new, from the scheduled-backup finding): page if the newest backup of each repository is older than 26 h
(nightly + 2 h slack). A schedule that exists isn't a backup that ran."""
import datetime as dt, glob, json, os, subprocess, sys
now = dt.datetime.now(dt.timezone.utc); MAX = dt.timedelta(hours=26); F = 0
r = subprocess.run(["restic", "-r", "/srv/examplevet/lab45-backup", "snapshots", "--json", "--latest", "1"], capture_output=True, text=True,
                   env={**os.environ, "RESTIC_PASSWORD_FILE": "/root/.restic-lab45"})
snaps = json.loads(r.stdout or "[]"); newest = max((dt.datetime.fromisoformat(s["time"][:26] + s["time"][-6:]) for s in snaps), default=None)
tgz = sorted(glob.glob("/srv/examplevet/backups/files-*.tgz"), key=os.path.getmtime)
newest_tgz = dt.datetime.fromtimestamp(os.path.getmtime(tgz[-1]), dt.timezone.utc) if tgz else None
for name, t in (("restic repo lab45-backup (Stage 4)", newest), ("nightly tar job /etc/cron.d/vet-backup (Stage 2)", newest_tgz)):
    if t is None: print(f"FAIL {name}: no backup has ever been written"); F = 1
    elif now - t > MAX: print(f"FAIL {name}: newest {t.astimezone(dt.timezone.utc):%Y-%m-%d %H:%M}Z, {(now - t).total_seconds() / 3600:.0f} h old (max 26 h)"); F = 1
    else: print(f"PASS {name}: newest {t.astimezone(dt.timezone.utc):%Y-%m-%d %H:%M}Z")
sys.exit(F)
