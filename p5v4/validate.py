"""validate.py NORMALIZER_MODULE: sample-based validation of a normalizer.
1) golden samples: hand-labelled expected fields  2) every field's type against ECS 9.5.0 (ecs_flat.yml)
3) parse rate per source  4) a cross-source timeline check."""
import collections, importlib, ipaddress, json, re, sys, yaml
from datetime import datetime
N = importlib.import_module(sys.argv[1])
ECS = yaml.safe_load(open("ecs-src/generated/ecs/ecs_flat.yml"))
recs = [json.loads(l) for l in open("samples.jsonl")]
out = N.normalize_all(recs) if hasattr(N, "normalize_all") else [N.normalize(r) for r in recs]
by_seq = {e.get("auditd.sequence"): e for e in out if "auditd.sequence" in e and getattr(N, "MERGES_AUDITD", False)}

print("1. golden samples")
gp = 0; G = [json.loads(l) for l in open("golden.jsonl")]
for g in G:
    e = out[g["sample"]] if g["sample"] < len(out) and not getattr(N, "MERGES_AUDITD", False) else None
    if e is None:                                     # merged output: find the event that came from this sample
        e = next((x for x in out if g["sample"] in x.get("_from", [])), {})
    bad = {k: (v, e.get(k, "<missing>")) for k, v in g["expect"].items()
           if (sorted(e.get(k, [])) != sorted(v) if k == "tags" else e.get(k, "<missing>") != v)}
    gp += not bad
    print(f"  {'PASS' if not bad else 'FAIL'}  #{g['sample']:<4}{recs[g['sample']]['source']:<20}" +
          ("" if not bad else "  " + "; ".join(f"{k}: want {w!r} got {h!r}" for k, (w, h) in list(bad.items())[:3])))
print(f"  {gp} of {len(G)} golden samples match")

print("\n2. field types against ECS 9.5.0")
def ok(t, v):
    if t == "ip":
        try: ipaddress.ip_address(v); return True
        except Exception: return False
    if t in ("long", "integer"): return isinstance(v, int) and not isinstance(v, bool)
    if t == "date": return isinstance(v, str) and bool(re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?Z$", v))
    if t in ("keyword", "wildcard", "match_only_text", "constant_keyword"): return isinstance(v, str)
    return True
tb = collections.Counter(); custom = collections.Counter(); av = collections.Counter()
for e in out:
    for k, v in e.items():
        if k.startswith("_"): continue
        f = ECS.get(k)
        if not f: custom[k.split(".")[0]] += 1; continue
        vals = v if isinstance(v, list) else [v]
        if isinstance(v, list) and "array" not in (f.get("normalize") or []): tb[f"{k} should not be a list"] += 1
        if not isinstance(v, list) and "array" in (f.get("normalize") or []): tb[f"{k} must be a list"] += 1
        for x in vals:
            if not ok(f["type"], x): tb[f"{k} ({f['type']}): {x!r}"[:90]] += 1
        allowed = [a["name"] for a in f.get("allowed_values") or []]
        for x in vals:
            if allowed and x not in allowed: av[f"{k}={x!r} not an allowed value"] += 1
for k, n in list(tb.items())[:8] + list(av.items())[:4]: print(f"  FAIL  {n:>3} × {k}")
print(f"  {sum(tb.values()) + sum(av.values())} type/value problems · non-ECS field sets: {dict(custom)}")

print("\n3. parse rate per source")
c = collections.defaultdict(lambda: [0, 0, 0])
for r, e in zip(recs, out) if not getattr(N, "MERGES_AUDITD", False) else [(None, e) for e in out]:
    s = e["event.dataset"]; c[s][0] += 1; c[s][1] += "_parse_failure" in e.get("tags", []); c[s][2] += "timestamp_from_observed" in e.get("tags", [])
for s, (n, f, t) in sorted(c.items()):
    print(f"  {s:<22}{n:>4} events  {f:>3} parse failures  {t:>3} timestamps from observed time")
fails = [e for e in out if "_parse_failure" in e.get("tags", [])]
for e in fails[:4]: print(f"     e.g. {e['event.dataset']}: {e['event.original'][:80]!r}  {e.get('error.message', '')[:60]}")

print("\n4. cross-source time check: the same request in nginx and in the portal's events (joined by request id)")
def t(s): return datetime.fromisoformat(s.replace("Z", "+00:00"))
ng = {e["http.request.id"]: e for e in out if e.get("event.dataset") == "p5v1.nginx.access" and "http.request.id" in e}
ev = [e for e in out if e.get("event.dataset") == "p5v1.portal.events" and e.get("http.request.id") in ng]
d = [abs((t(e["@timestamp"]) - t(ng[e["http.request.id"]]["@timestamp"])).total_seconds()) for e in ev]
print(f"  {len(ev)} pairs · largest difference {max(d):.3f} s · {'PASS' if max(d) < 1 else 'FAIL'} (must be under 1 s)")
