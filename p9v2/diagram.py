#!/usr/bin/env python3
"""diagram.py design.yaml OUT.dot [--highlight out/findings.yaml]: draw the model as a data-flow diagram with trust zones.
Generated from the same model the reviewer reads, so the picture and the review can't disagree."""
import re, sys, textwrap, yaml
D = yaml.safe_load(open(sys.argv[1])); out = sys.argv[2]
hot, spof = {}, set(); ASB = {"F15"} if "--as-built" in sys.argv else set()   # V1 FALSE: no second factor on bastion → srv
if "--highlight" in sys.argv:
    for f in yaml.safe_load(open(sys.argv[sys.argv.index("--highlight") + 1])):
        if f["kind"] == "dependency": spof |= set(re.findall(r"^(\w+) \(", f["finding"]))
TC = {"untrusted": "#F6E3DF", "internal": "#E6EFF4", "partner": "#F7EBD3", "third-party": "#EFE7F5"}
L = ['digraph G { rankdir=LR; fontname="Inter"; node [fontname="Inter", shape=box, style="rounded,filled", fillcolor=white, fontsize=11];',
     'edge [fontname="Inter", fontsize=9, color="#7A8791"]; compound=true; nodesep=0.35; ranksep=0.6;']
for z, zv in D["zones"].items():
    L.append(f'subgraph "cluster_{z}" {{ label="{z} ({zv["trust"]})"; style="rounded,filled"; fillcolor="{TC[zv["trust"]]}"; color="#9AA5AD"; fontsize=12;')
    for c, cv in D["components"].items():
        if cv["zone"] == z:
            st = ', style="rounded,filled,dashed"' if cv["status"] == "planned" else ""
            pw = ', penwidth=3, color="#C0392B"' if c in spof else ""
            lab = c + "\\n" + "\\n".join(textwrap.wrap(cv["desc"].split(":")[0], 26)[:2]) + (f'\\n{" ".join(cv["stores"])}' if cv.get("stores") else "")
            L.append(f'"{c}" [label="{lab}"{st}{pw}];')
    L.append("}")
RED = {("sup", "bastion"), ("bastion", "srv")}; ORG = {("web", "assistant"), ("assistant", "db"), ("assistant", "llm")}
for f in D["flows"]:
    e = (f["src"], f["dst"]); col = "#C0392B" if e in RED else "#D9822B" if e in ORG else "#7A8791"
    w = 2.5 if col != "#7A8791" else 1
    sty = ', style=dashed' if f["auth"] == "none" else ""
    lab = f'{f["id"]} {f["auth"]}' + (" (as built: key)" if f["id"] in ASB else "")
    L.append(f'"{f["src"]}" -> "{f["dst"]}" [label="{lab}", color="{col}", penwidth={w}{sty}];')
for a, bs in D["dependencies"].items():
    for b in bs: L.append(f'"{a}" -> "{b}" [style=dotted, color="#9AA5AD", arrowhead=onormal, label="needs", fontcolor="#9AA5AD"];')
L.append("}")
open(out, "w").write("\n".join(L))
