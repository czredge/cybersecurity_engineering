#!/usr/bin/env python3
"""render_case.py CASE.yaml > CASE.md: readable incident record from the structured one (the YAML stays the source of truth)."""
import sys, yaml
c = yaml.safe_load(open(sys.argv[1])); o = []
o += [f"# {c['id']}: {c['title']}", "", f"**Status** {c['status']} · **Severity** {c['severity']} ({c['severity_rationale']}) · **Opened** {c['opened_utc']}", "",
      f"**Detection** {c['detection']['source']} · raised {c['detection']['raised_utc']} · {c['detection']['triage']}", "", "## Scope"]
o += [f"- **{k}:** {', '.join(v)}" for k, v in c["scope"].items()]
o += ["", f"## Timeline (UTC) · evidence register `{c['evidence_register']}`", "", "| UTC | What | Evidence |", "|---|---|---|"]
o += [f"| {t['utc'][11:19]} | {t['what']} | {', '.join(t['evidence'])} |" for t in c["timeline"]]
o += ["", "## Findings", "", "| ID | Finding | Confidence | Evidence |", "|---|---|---|---|"]
o += [f"| {f['id']} | {f['finding']} | {f['confidence']} | {', '.join(f['evidence'])} |" for f in c["findings"]]
o += ["", "**Unknowns:** " + "; ".join(c["unknowns"]), "", "## Ownership", f"- Incident lead: {c['ownership']['incident_lead']}"]
o += [f"- {r['role']}: {r['owner']}" for r in c["ownership"]["roles"]]
o += ["", "## Escalation", "", "| UTC | Trigger | To | Decision |", "|---|---|---|---|"]
o += [f"| {e['utc'][11:16]} | {e['trigger']} | {e['to']} | {e['decision']} |" for e in c["escalation"]]
o += ["", "## Decisions"] + [f"- {d['utc'][11:16]}: {d['decision']} (by {d['by']}; {d['reason']})" for d in c["decisions"]]
o += ["", "## Actions", "", "| ID | Action | Owner | Due (UTC) | Status |", "|---|---|---|---|---|"]
o += [f"| {a['id']} | {a['action']} | {a['owner']} | {a['due_utc'][:16].replace('T', ' ')} | {a['status']} |" for a in c["actions"]]
o += ["", "## Investigator activity (traces we left)", ""] + [f"- {a['utc'][11:19]}: {a['did']} → {a['traces']}" for a in c["investigator_activity"]]
h = c["handover"]
o += ["", f"## Handover {h['utc'][11:16]} · {h['from']} → {h['to']}", f"- **State:** {h['state']}", f"- **Next:** {'; '.join(h['next_actions'])}",
      f"- **Open questions:** {'; '.join(h['open_questions'])}", f"- **Risks:** {'; '.join(h['risks'])}", "", "**Closure criteria:** " + "; ".join(c["closure_criteria"]), "",
      "_Lab: simulated compromise SIM-2026-012, investigated as if real. All names, keys and data are fictional; stand-in roles are marked._"]
print("\n".join(o))
