#!/usr/bin/env python3
"""review.py design.yaml: find failure paths in a design model.
Trust-boundary crossings · third-party data · single points of failure · common-mode backups · recovery cycles ·
attack paths to crown jewels · detection latency. Each finding names the P9-V1 requirement it breaks."""
import itertools, sys, yaml, networkx as nx
D = yaml.safe_load(open(sys.argv[1])); C, Z, FL, CR = D["components"], D["zones"], D["flows"], D["credentials"]
# v2 --as-built VERIFY.txt: a claim that is FALSE in the lab changes the model. Review what's built, not what's drawn.
ASBUILT = {"V1": ("F15", "auth", "key")}   # no PAM on the server's sshd → no second factor on bastion → srv
if "--as-built" in sys.argv:
    vt = open(sys.argv[sys.argv.index("--as-built") + 1]).read()
    for v, (fid, k, val) in ASBUILT.items():
        if f"FALSE {v} " in vt:
            f = next(x for x in FL if x["id"] == fid); print(f"as-built: {v} is FALSE → {fid} {k}: {f[k]} → {val}"); f[k] = val
    print()
zone = lambda c: C[c]["zone"]; trust = lambda c: Z[zone(c)]["trust"]
CROWN = {"A1", "A2", "A3", "A6"}; WEAK = {"none", "password", "key", "apikey"}   # single factor or none
F = []
def find(fid, kind, what, req, path=None): F.append((fid, kind, what, req)); print(f"{fid:5} {kind:12} {what}" + (f"\n{'':19}path: {path}" if path else "") + f"\n{'':19}breaks: {req}")
# FP1 trust boundary crossings without authentication or encryption
for f in FL:
    if zone(f["src"]) != zone(f["dst"]) and (f["auth"] == "none" and f["src"] != "client" or f["enc"] == "none"):
        find(f["id"], "boundary", f"{f['src']} → {f['dst']} crosses {zone(f['src'])} → {zone(f['dst'])} with auth={f['auth']}, enc={f['enc']} ({f['purpose']})",
             "integrity of deposits (REQ-09 scope); any boundary needs authentication" if f["dst"] == "web" else "C/I of the data on it")
# FP2 personal or clinical data sent to a third party without an agreement
for f in FL:
    if trust(f["dst"]) == "third-party" and set(f["data"]) & {"A1", "A2", "A3"} and not Z[zone(f["dst"])].get("agreement"):
        find(f["id"], "third-party", f"{f['data']} to {zone(f['dst'])} with no agreement: {f['purpose']}", "N1 (client data), REQ-10 scope; Privacy lead must approve")
# FP3 single points of failure per process and site, using dependencies
G = nx.DiGraph([(a, b) for a, bs in D["dependencies"].items() for b in bs])
def needs(c): return {c} | (nx.descendants(G, c) if c in G else set())
for pid, p in D["processes"].items():
    sites = p.get("needs_by_site") or {s: p["needs"] for s in p["sites"]}
    allneed = {s: set().union(*(needs(c) for c in cs)) for s, cs in sites.items()}
    for c in sorted(set.intersection(*allneed.values())):
        if c.startswith("pcs") or c == "client": continue
        if len(sites) > 1: find("SPOF", "dependency", f"{c} ({C[c]['zone']}): losing it stops {pid} {p['name']} at all {len(sites)} sites: {', '.join(sites)}",
                               "REQ-01 (clinical history at every clinic within 1 h)" if pid == "P2" else pid)
    for s, need in allneed.items():
        remote = sorted(c for c in need if zone(c) != f"clinic-{s}" and not c.startswith("pcs") and pid == "P2")
        if remote: find("SPOF", "dependency", f"{pid} at {s} depends on another site: {remote}", "REQ-01, REQ-13 (Eastgate)")
# FP4 common mode: every copy of a crown-jewel store destroyable from one place
for a in CROWN:
    homes = [c for c, v in C.items() if a in v.get("stores", [])]
    if not homes: continue
    killers = {}
    for c in homes: killers[c] = {c}                                          # whoever holds a host can destroy what's on it
    for s in CR:
        for o in s["opens"]:
            if o in homes and ("delete" in s["rights"] or o == s["stored_on"]): killers[o] |= {s["stored_on"]}
    common = set.intersection(*killers.values())
    if len(homes) > 1 and common or a == "A6" and common:
        find("CMODE", "common-mode", f"{a} lives on {homes}; control of {sorted(common)} can destroy every copy", "REQ-05 (no single account can delete backups)")
# FP5 recovery cycles: to rebuild X you need something that lives on X
for c, needs_ in D["restore"].items():
    inside = [n for n in needs_ if n.startswith("S") and next(s for s in CR if s["id"] == n)["stored_on"] == c]
    if inside: find("CYCLE", "recovery", f"rebuilding {c} needs {inside}, which are stored on {c}", "REQ-01, REQ-04 (restore can't start)")
# FP6 attack paths from untrusted, partner and third-party zones to crown jewels: weak flows + credential reach
A = nx.DiGraph()
for f in FL:
    if "own rows only" in f.get("grant", ""): continue   # v3: the same scoped grant, modelled as a flow
    if f["auth"] in WEAK: A.add_edge(f["src"], f["dst"], how=f"{f['id']} {f['auth']}")
for s in CR:
    if "own rows only" in s["rights"]: continue   # v3: a grant scoped to the signed-in client doesn't reach other clients' data (v2 ignored rights)
    for o in s["opens"]: A.add_edge(s["stored_on"], o, how=f"{s['id']} {s['rights'][:24]}")
starts = [c for c in C if trust(c) in ("untrusted", "partner", "third-party") and c in A]
jewels = {c for c, v in C.items() if set(v.get("stores", [])) & CROWN}
for st, j in itertools.product(starts, sorted(jewels)):
    if st == j: continue
    for p in nx.all_simple_paths(A, st, j, cutoff=6):   # v2: every path; v1's shortest path hid the assistant route
        hops = " → ".join(f"{a} [{A[a][b]['how']}]" for a, b in zip(p, p[1:])) + f" → {j}"
        find("PATH", "attack path", f"{st} ({zone(st)}) reaches {j} {sorted(set(C[j]['stores']) & CROWN)} with no hop needing two factors",
             "REQ-08 (second factor)" if "sup" in p else "REQ-10 (only the client's own data)" if "assistant" in p else "N1", hops)
# FP7 detection latency
for c, m in D["monitoring"].items():
    if m["latency_h"] * 60 > 15: find("DETECT", "detection", f"{c} logs reach {m['to']} after up to {m['latency_h']} h", "REQ-06 (detect within 15 min)")
print(f"\n{len(F)} findings · " + " · ".join(f"{k} {sum(1 for x in F if x[1] == k)}" for k in dict.fromkeys(x[1] for x in F)))
yaml.safe_dump([dict(id=a, kind=b, finding=c, breaks=d) for a, b, c, d in F], open("out/findings.yaml", "w"), sort_keys=False, width=200)
