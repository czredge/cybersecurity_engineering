#!/usr/bin/env python3
"""diagram.py: draw platform.yaml as a Mermaid flowchart (platform.mmd), one column per layer. Risky flows are red and dashed."""
import yaml
P = yaml.safe_load(open("platform.yaml"))
out = ["flowchart LR", "  classDef risk stroke:#BE412B,color:#BE412B", "  analyst([analyst])"]
for L in P["layers"]:
    out.append(f'  subgraph L_{L}["{L}"]')
    out += [f'    {c["id"]}["{c["name"]}' + (f'<br/><i>if down: {c["fails"]}</i>' if c.get("fails") else "") + '"]'
            for c in P["components"] if c["layer"] == L]
    out.append("  end")
links = []
for i, f in enumerate(P["flows"]):
    lab = f["via"] + (f" · TLS: {f['tls']}" if f["tls"] != "n/a" else "")
    out.append(f'  {f["from"]} {"-.->" if f.get("risk") else "-->"}|"{lab}"| {f["to"]}')
    if f.get("risk"): links.append(i)
out += [f"  linkStyle {i} stroke:#BE412B,stroke-width:2px,color:#BE412B" for i in links]
open("platform.mmd", "w").write("\n".join(out) + "\n")
print(f"platform.mmd: {len(P['components'])} components, {len(P['flows'])} flows, {len(links)} marked as risks")
