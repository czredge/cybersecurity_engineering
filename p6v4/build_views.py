#!/usr/bin/env python3
"""build_views.py v1|v2: build the analyst view and the management view (self-contained HTML, inline SVG, no scripts loaded).
v2 fixes what v1 got wrong:
  1. freshness counted events stamped in the future (generated history runs to 18:30): negative ages
  2. the current, partial week was drawn as a full week: a fake drop
  3. hours with no failures were missing, and the line joined across them
  4. the volume chart showed the web stream's 30-day retention as a collapse in traffic"""
import datetime as dt, html, json, sys
import metrics as m
V = sys.argv[1] if len(sys.argv) > 1 else "v2"
NOW = dt.datetime.now(dt.timezone.utc).astimezone()
E = html.escape

CSS = """
:root{--surface:#fcfcfb;--panel:#ffffff;--ink:#0b0b0b;--ink2:#52514e;--muted:#8a8984;--grid:#e6e5e0;--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;
--good:#0ca30c;--warn:#fab219;--serious:#ec835a;--crit:#d03b3b;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--surface:#1a1a19;--panel:#232322;--ink:#f0efec;--ink2:#c3c2b7;--muted:#8f8e88;--grid:#34332f;--s1:#3987e5;--s2:#d95926;--s3:#199e70;color-scheme:dark}}
:root[data-theme="dark"]{--surface:#1a1a19;--panel:#232322;--ink:#f0efec;--ink2:#c3c2b7;--muted:#8f8e88;--grid:#34332f;--s1:#3987e5;--s2:#d95926;--s3:#199e70;color-scheme:dark}
body{margin:0;background:var(--surface);color:var(--ink);font:15px/1.45 Inter,system-ui,sans-serif}
main{max-width:1200px;margin:0 auto;padding:24px 16px}
h1{font-size:26px;margin:0 0 2px}h2{font-size:17px;margin:0 0 10px}.sub{color:var(--ink2);margin:0 0 18px}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));margin-bottom:14px}
.card{background:var(--panel);border:1px solid var(--grid);border-radius:12px;padding:16px}
.big{font-size:34px;font-weight:700}.lab{color:var(--ink2);font-size:13px}.note{color:var(--muted);font-size:12px;margin-top:8px}
table{border-collapse:collapse;width:100%;font-size:14px}td,th{text-align:left;padding:6px 8px;border-bottom:1px solid var(--grid)}th{color:var(--ink2);font-weight:600}
.st{display:inline-flex;gap:6px;align-items:center;font-weight:600}.st i{width:10px;height:10px;border-radius:50%;display:inline-block}
svg text{fill:var(--ink2);font-size:11px}
"""
def page(title, sub, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><style>{CSS}</style></head><body><main><h1>{E(title)}</h1><p class="sub">{E(sub)}</p>{body}</main></body></html>"""

def status(level, label):
    c = {"good": "var(--good)", "warning": "var(--warn)", "serious": "var(--serious)", "critical": "var(--crit)"}[level]
    icon = {"good": "✓", "warning": "!", "serious": "!", "critical": "✕"}[level]
    return f'<span class="st"><i style="background:{c}"></i>{icon} {E(label)}</span>'

def line_chart(points, w=1100, h=220, ylab=""):
    if not points: return "<p>no data</p>"
    xs = [p[0] for p in points]; ys = [p[1] for p in points]; t0, t1 = min(xs), max(xs); ymax = max(ys) or 1
    X = lambda t: 40 + (w - 60) * (t - t0).total_seconds() / max((t1 - t0).total_seconds(), 1)
    Y = lambda v: h - 30 - (h - 50) * v / ymax
    grid = "".join(f'<line x1="40" x2="{w-20}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--grid)"/><text x="34" y="{Y(v)+4:.1f}" text-anchor="end">{v}</text>' for v in (0, ymax // 2, ymax))
    days = sorted({p.date() for p in xs})
    ticks = "".join(f'<text x="{X(dt.datetime.combine(d, dt.time(12), xs[0].tzinfo)):.0f}" y="{h-10}" text-anchor="middle">{d:%a %d}</text>' for d in days)
    path = "M" + " L".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in points)
    hits = "".join(f'<circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="6" fill="transparent"><title>{t:%a %d %b %H:00}: {v} failures</title></circle>' for t, v in points)
    return f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{E(ylab)}">{grid}{ticks}<path d="{path}" fill="none" stroke="var(--s1)" stroke-width="2"/>{hits}</svg>'

def bar_chart(rows, w=540, h=220, partial=None, fmt=lambda v: f"{v:,}"):
    ymax = max(r[1] for r in rows) or 1; n = len(rows); bw = (w - 60) / n
    Y = lambda v: h - 30 - (h - 50) * v / ymax
    out = [f'<line x1="40" x2="{w-10}" y1="{h-30}" y2="{h-30}" stroke="var(--grid)"/>']
    for i, (lab, v) in enumerate(rows):
        x = 44 + i * bw; y = Y(v); is_p = partial and i == n - 1
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-4:.1f}" height="{h-30-y:.1f}" rx="3" fill="var(--s1)"><title>week of {lab}: {fmt(v)}</title></rect>')
        if i % 2 == 0 or i == n - 1: out.append(f'<text x="{x+bw/2-2:.1f}" y="{h-12}" text-anchor="middle">{lab}</text>')
    out.append(f'<text x="44" y="{Y(ymax)-6:.1f}">{fmt(ymax)}</text>')
    return f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">{"".join(out)}</svg>'

def stacked_weeks(rows, w=540, h=220):
    weeks = sorted({r[0] for r in rows}); S = ["auth", "web", "dns"]; col = {"auth": "var(--s1)", "web": "var(--s2)", "dns": "var(--s3)"}
    val = {(r[0], r[1]): r[2] for r in rows}; tot = {wk: sum(val.get((wk, s), 0) for s in S) for wk in weeks}; ymax = max(tot.values())
    bw = (w - 60) / len(weeks); out = []
    for i, wk in enumerate(weeks):
        y0 = h - 30
        for s in S:
            v = val.get((wk, s), 0); hh = (h - 50) * v / ymax
            if hh > 0: out.append(f'<rect x="{44+i*bw:.1f}" y="{y0-hh:.1f}" width="{bw-3:.1f}" height="{max(hh-2,0):.1f}" fill="{col[s]}"><title>week of {wk:%d %b}: {s} {v:,}</title></rect>')
            y0 -= hh
        if i % 3 == 0: out.append(f'<text x="{44+i*bw+bw/2:.1f}" y="{h-12}" text-anchor="middle">{wk:%d %b}</text>')
    leg = " ".join(f'<span class="st"><i style="background:{col[s]}"></i>{s}</span>' for s in S)
    return f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">{"".join(out)}</svg><div class="lab">{leg}</div>'

# ---------------- analyst view ----------------
H = m.health(V)
fph = m.failures_per_hour()
if V == "v2":   # fill empty hours with 0 so the line doesn't join across them
    have = {t: v for t, v in fph}; t = fph[0][0]; end = fph[-1][0]; fill = []
    while t <= end: fill.append((t, have.get(t, 0))); t += dt.timedelta(hours=1)
    fph = fill
health_cards = ""
for h_ in H:
    lvl = "good" if 0 <= h_["newest_age_min"] <= 30 else ("critical" if h_["newest_age_min"] < 0 else "warning")
    lab = f"newest event {h_['newest_age_min']} min ago"
    extra = f'<div class="note">{status("serious", f"{h_[chr(102)+"uture"]} events stamped in the future: excluded")}</div>' if V == "v2" and h_["future"] else ""
    health_cards += f'<div class="card" data-metric="{h_["stream"]}.last24" data-value="{h_["last24"]}"><div class="lab">{h_["stream"]}</div><div class="big">{h_["last24"]:,}</div><div class="lab">events, last 24 h</div><div style="margin-top:6px">{status(lvl, lab)}</div>{extra}</div>'
B = m.bursts(); NS = m.new_sources()
burst_rows = "".join(f"<tr><td>{E(r[0])}</td><td>{E(r[1])}</td><td>{r[2]}</td><td>{r[3]:%a %d %H:%M:%S}</td><td>{r[4]:%H:%M:%S}</td></tr>" for r in B)
new_rows = "".join(f"<tr><td>{E(r[0])}</td><td>{E(r[1])}</td><td>{r[2]:%a %d %H:%M}</td><td>{r[3]}</td></tr>" for r in NS)
analyst = page("ExampleVet SOC · analyst view", f"Built {NOW:%Y-%m-%d %H:%M %Z} · build {V} · lab data: background history is generated (synthetic); incident-day events are real lab output",
  f"""<h2>Pipeline health</h2><div class="grid">{health_cards}</div>
<div class="card" style="margin-bottom:14px"><h2>Failed logins per hour · last 7 days</h2>{line_chart(fph, ylab='failed logins per hour')}<div class="note">{'empty hours drawn as 0' if V=='v2' else ''}</div></div>
<div class="grid"><div class="card" data-metric="bursts" data-value="{len(B)}"><h2>Brute-force candidates (≥10 failures in 60 s)</h2><table><tr><th>source</th><th>user</th><th>failures</th><th>first</th><th>last</th></tr>{burst_rows}</table></div>
<div class="card" data-metric="new_sources" data-value="{len(NS)}"><h2>New user → source pairs (first seen in 7 days)</h2><table><tr><th>user</th><th>source</th><th>first seen</th><th>events</th></tr>{new_rows}</table></div></div>
<div class="card"><h2>Open: {m.INCIDENT['id']}</h2><p>{E(m.INCIDENT['what'])}</p><p class="lab">Pivot queries: p6v3/queries/q1–q6 · answer: investigation-answer.md</p></div>""")

# ---------------- management view ----------------
WF = m.weekly_failures(V); live = sum(1 for c in m.COVERAGE if c[3]); coll = sum(1 for c in m.COVERAGE if c[2])
cov_rows = "".join(f"<tr><td>{c[0]}</td><td>{E(c[1])}</td><td>{status('good','collected') if c[2] else status('critical','not collected')}</td><td>{status('good','rule live') if c[3] else status('warning','no rule yet')}</td></tr>" for c in m.COVERAGE)
vol = m.weekly_volume(V)
if V == "v2":
    vol_html = bar_chart([(f"{w:%d %b}", n) for w, s, n in vol if s == "auth"][-12:-1] if False else [(f"{r[0]:%d %b}", r[2]) for r in vol if r[1] == "auth"][-13:-1], fmt=lambda v: f"{v:,}")
    vol_note = "Authentication events per complete week (365-day retention, so the whole window is kept). Web (30 days) and DNS (90 days) aren't shown as trends: their older weeks were deleted by policy, not quiet."
else:
    vol_html = stacked_weeks(vol); vol_note = "Events stored per week, all streams."
mgmt = page("ExampleVet security · management summary", f"November 2026 · built {NOW:%Y-%m-%d} · build {V} · lab: background history is generated",
  f"""<div class="grid">
<div class="card" data-metric="incidents" data-value="1"><div class="lab">Incidents this month</div><div class="big">1</div><div class="lab">{m.INCIDENT['id']} · {E(m.INCIDENT['status'])}</div></div>
<div class="card" data-metric="names_searched" data-value="{m.INCIDENT['names_searched']}"><div class="lab">Client records looked up by the attacker</div><div class="big">{m.INCIDENT['names_searched']}</div><div class="lab">names searched; which records were returned isn't logged yet</div></div>
<div class="card" data-metric="rules_live" data-value="{live}"><div class="lab">Priority threats with a live detection rule</div><div class="big">{live} of {len(m.COVERAGE)}</div><div class="lab">data collected for {coll} of {len(m.COVERAGE)}</div></div>
<div class="card"><div class="lab">How {m.INCIDENT['id']} was found</div><div style="font-weight:600;margin-top:6px">{E(m.INCIDENT['found_by'])}</div></div></div>
<div class="grid"><div class="card"><h2>Failed logins per week</h2>{bar_chart([(f"{r[0]:%d %b}", r[1]) for r in WF])}<div class="note">{'complete weeks only' if V=='v2' else ''}</div></div>
<div class="card"><h2>{'Security data kept per week' if V=='v1' else 'Authentication data per week'}</h2>{vol_html}<div class="note">{E(vol_note)}</div></div></div>
<div class="card" style="margin-bottom:14px"><h2>Detection coverage of priority threats</h2><table><tr><th></th><th>threat</th><th>data</th><th>detection</th></tr>{cov_rows}</table></div>
<div class="card"><h2>Next 30 days</h2><ol><li>Live rule for account takeover (UC7): {m.INCIDENT['id']} would have alerted in seconds.</li><li>Log which client records a search returns.</li><li>Encrypt and authenticate the platform's own connections (P6-V2 findings).</li></ol></div>""")
open(f"out/analyst-{V}.html", "w").write(analyst); open(f"out/management-{V}.html", "w").write(mgmt)
print(f"built out/analyst-{V}.html, out/management-{V}.html")
