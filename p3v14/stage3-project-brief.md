# Stage 3 project: brief and hand-in checklist

**Build a security plan for a small environment.** Identify what matters, assess the risks, model the threats, map attacker behavior, choose controls, and decide what to monitor, with evidence for every claim.

Stage 3 goal: *turn security objectives into a risk-based plan that someone else could act on.* Stage 4 implements this plan, so write it for that reader.

---

## Choose your environment

Choose your own environment, **not ExampleVet**: a home lab, a small office you know, a club's website, or your Stage 2 lab server and its service. `stage3-example/` is the worked example for ExampleVet, assembled from the real outputs of P3-V2 to P3-V13. Use it to see the shape, not to copy.

Fictional or lab data only: reserved domains (`example.com`, `.example`, `.test`) and private or documentation IP ranges. No real names, credentials, or production identifiers.

---

## Deliverables and requirements

Put all eight files in one folder. The file names matter: `check_package.py` looks for them.

### 1. Assets: `assets.csv` (P3-V2)
- [ ] `id, asset, category, owner, location, data, C, I, A, exposure, notes`.
- [ ] At least six categories: users, applications, data, devices, network, and third parties or cloud services.
- [ ] Every asset has an owner, even if it's "the practice manager".

### 2. Risk register: `risk-register.csv` (P3-V3)
- [ ] `id, risk, threat, vulnerability, assets, existing_controls, L, I, treatment, option, owner, L2, I2, rationale`.
- [ ] At least five risks. Likelihood and impact from 1 to 5, before (`L`, `I`) and after treatment (`L2`, `I2`).
- [ ] Every risk has a treatment and an owner. Residual risk is never higher than inherent risk.

### 3. Threat model: `threat-model.md` (P3-V6)
- [ ] The four questions: what are we working on, what can go wrong, what are we going to do about it, and did we do a good job?
- [ ] A data flow diagram with its trust boundaries (an image or a Mermaid file is fine).
- [ ] Threats found with STRIDE, the mitigations you chose, and at least three misuse tests.
- [ ] A short review: what you missed, and how you found out.

### 4. ATT&CK mapping: `attack-mapping.csv` (P3-V9)
- [ ] `step, procedure, technique, tactic, evidence, risk`.
- [ ] Six to twelve steps of one realistic attack on your environment.
- [ ] `evidence` is `observed`, `assumed`, or `unknown`. Every step links to a risk in the register.
- [ ] Name the ATT&CK version you used. IDs and tactics must be valid in it.

### 5. Preventive controls: `controls.csv` (P3-V4, P3-V7)
- [ ] `id, control, type, risks, techniques, owner, status, verification`.
- [ ] At least one preventive control for every risk scoring 15 or more (L × I).
- [ ] Every technique a control cites is in your mapping. Every control has an owner, a status, and a way to verify it.

### 6. Telemetry requirements: `telemetry.csv` (P3-V11)
- [ ] `technique, evidence_type, source, key_fields, retention, available_today, volume_estimate, notes`.
- [ ] One row per mapped technique, including the ones you decide **not** to monitor, and why.

### 7. Detection value: `detection-value.md` (P3-V12, P3-V13)
- [ ] At least two prioritized opportunities, as `## D1` and `## D2`.
- [ ] The six questions answered for each: what it detects, what it misses, what it costs, who responds, how you'd validate it, and what you'd stop doing to afford it.
- [ ] Every number labeled `measured`, `assumed`, or `estimated`. No savings per alert.

### 8. Decision log: `decisions.md`
- [ ] Your five most important decisions, one page: what you chose, the alternatives, why, and what would change your mind.

---

## Check it

```bash
python3 check_package.py my-package/ --attack data/enterprise-attack.json
```

It checks structure and cross-references: files present, scores, owners, links between files, ATT&CK IDs, labels on numbers, and safe identifiers. It doesn't judge quality: a package can pass and still be shallow. The kit's README shows how to download the ATT&CK data; without it, the ATT&CK check is skipped with a warning.

Reference runs:

| Package | Result |
| --- | --- |
| `stage3-example/` | 17 of 17 checks pass (`check-run2.txt`) |
| `draft-with-mistakes/` | fails, with six typical mistakes (`check-draft.txt`) |

Fix `draft-with-mistakes/` until it passes, and explain each fix in one line. It's the fastest way to learn what the checker wants.

## If AI drafted any part

Say which parts. Run the checks, and record what the AI got wrong and how you found out. A wrong ATT&CK ID, an invented statistic, or a control that doesn't address its risk all count.

## Hand-in

- [ ] The folder with all eight files.
- [ ] The checker's output from your final run.
- [ ] The ATT&CK version you used.
- [ ] The decision log.

## Rubric

The same six questions as every stage, each scored 0 (missing), 1 (partial), or 2 (complete), for a total out of 12: understanding, implementation, verification, troubleshooting, communication, and judgment.
