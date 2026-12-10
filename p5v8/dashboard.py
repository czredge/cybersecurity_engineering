"""dashboard.py (LAB ONLY): build pipeline-health.html from results/*/health.json. Self-contained: inline SVG, no scripts."""
import json, html
R = {p: json.load(open(f"results/{p}/health.json")) for p in ("none", "v1", "v2")}
SRCS = ["web", "auth", "dns", "endpoint", "app"]
def spark(vals, w=210, h=40, color="#2B5C8A", bad=None):
    pts = [(i, v) for i, v in enumerate(vals) if v is not None]
    if not pts: return f'<svg width="{w}" height="{h}"></svg>'
    mx = max(max(abs(v) for _, v in pts), 1e-9); n = max(len(vals) - 1, 1)
    poly = " ".join(f"{i * w / n:.1f},{h - 4 - (abs(v) / mx) * (h - 8):.1f}" for i, v in pts)
    dots = "".join(f'<circle cx="{i * w / n:.1f}" cy="{h - 4 - (abs(v) / mx) * (h - 8):.1f}" r="2.5" fill="#C0392B"/>' for i, v in pts if bad and bad(v))
    zeros = "".join(f'<rect x="{i * w / n - 3:.1f}" y="0" width="6" height="{h}" fill="#C0392B" opacity="0.25"/>' for i, v in enumerate(vals) if v == 0 and color == "#2B5C8A")
    return f'<svg width="{w}" height="{h}" role="img">{zeros}<polyline points="{poly}" fill="none" stroke="{color}" stroke-width="2"/>{dots}</svg>'
H = R["v2"]
rows = ""
for s in SRCS:
    se = H["series"][s][:-1]; sm = H["summary"][s]
    rows += f"""<tr><th>{s}</th><td>{spark([w['n'] for w in se])}</td><td>{spark([w['lag_p95'] for w in se], color='#B9770E', bad=lambda v: abs(v) > 60)}</td>
<td>{spark([w['fail_pct'] for w in se], color='#6E45A0', bad=lambda v: v > 5)}</td><td class=num>{sm['completeness_pct']}%</td><td class=num>{sm['dropped_by_policy']:,}</td><td class=num>{sm['bytes_delivered']/1000:,.0f} KB</td></tr>"""
alerts = "".join(f"<li><code>{html.escape(a)}</code></li>" for a in H["alerts"])
cmp_rows = ""
for p, label in (("none", "no filter"), ("v1", "v1: drop all DEBUG + all PAM"), ("v2", "v2: keep DEBUG auth: + sshd PAM")):
    tot = sum(v["bytes_delivered"] for v in R[p]["summary"].values()); base = sum(v["bytes_delivered"] for v in R["none"]["summary"].values())
    ucs = "".join(f'<td class="{"ok" if n else "bad"}">{"✓" if n else "✗ 0"}</td>' for n in R[p]["use_cases"].values())
    cmp_rows += f"<tr><th>{label}</th><td class=num>{tot/1000:,.0f} KB</td><td class=num>{100 - 100*tot/base:.0f}%</td><td class=num>{tot/180*86400/1e6:,.0f} MB/day*</td>{ucs}</tr>"
uc_heads = "".join(f"<th>{k.split()[0]}</th>" for k in H["use_cases"])
page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Pipeline Health</title><style>
:root{{--bg:#F4F6F8;--panel:#fff;--ink:#17222B;--muted:#5B6770;--bad:#C0392B;--ok:#1F7A6D}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px}} h1{{font-size:24px;margin:0 0 4px}} .sub{{color:var(--muted);margin:0 0 20px}}
section{{background:var(--panel);border-radius:12px;padding:16px 18px;margin-bottom:16px;overflow-x:auto}} h2{{font-size:15px;margin:0 0 10px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}}
table{{border-collapse:collapse;width:100%}} th,td{{padding:6px 10px;text-align:left;border-bottom:1px solid #E4E8EB;white-space:nowrap}} td.num{{text-align:right;font-variant-numeric:tabular-nums}}
.ok{{color:var(--ok);font-weight:600}} .bad{{color:var(--bad);font-weight:600}} ul{{margin:0;padding-left:18px}} code{{font-size:13px}} .note{{color:var(--muted);font-size:13px;margin-top:8px}}
</style></head><body><main>
<h1>Pipeline health · lab run v2</h1><p class="sub">180 s of SIMULATED sources through a real collector pipeline · 10 s windows · faults injected on a schedule (lab only)</p>
<section><h2>Alerts</h2><ul>{alerts}</ul></section>
<section><h2>Per source</h2><table><tr><th>source</th><th>events / 10 s</th><th>lag p95 (arrival − event)</th><th>parse failures %</th><th>complete*</th><th>filtered by policy</th><th>delivered</th></tr>{rows}</table>
<p class="note">* completeness = delivered ÷ (sent − dropped by policy). Policy drops are counted separately so a filter never looks like loss; the count matches the collector's own filter counter. Red bands: windows with zero events. Red dots: over threshold (lag &gt; 60 s, parse &gt; 5%).</p></section>
<section><h2>Filtering choices</h2><table><tr><th>policy</th><th>bytes (180 s)</th><th>saved</th><th>per day</th>{uc_heads}</tr>{cmp_rows}</table>
<p class="note">* per day = the same rate for 24 h [estimated]. UC-A admin SSH login · UC-B curl by the web user · UC-C token validation failures · UC-D DNS under exfil.example · UC-E interactive PAM session (sshd).</p></section>
</main></body></html>"""
open("pipeline-health.html", "w").write(page); print("wrote pipeline-health.html", len(page), "bytes")
