# P5-V9 · Stage 5 Project

Stage 5 · Data Engineering · Lesson 63 of 98

*Your Stage 5 portfolio project: a security data pipeline that collects, parses, enriches, stores and checks its own health.*

**Book and video:** chapter P5-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Design a security data pipeline, with evidence that it collects, parses, stores, and recovers.

## Before you start

Your Stage 4 project, and the labs from P5-V1 to P5-V8. Time: about 15 to 20 hours.

## Files

In this folder:

- `attack_map.py`
- `check-draft-run1.txt`
- `check-draft.txt`
- `check-run1.txt`
- `check-run2.txt`
- `check_package.py`
- `draft-with-mistakes/` (48 files)
- `stage5-example/` (48 files)
- `stage5-project-brief.md`

## Steps

1. Read `stage5-project-brief.md`. Use your Stage 4 environment, not ExampleVet. Fictional data only.
2. Build the package:

| File | What it contains |
| --- | --- |
| `collection-plan.csv` | Each source, its use case, method, and test |
| `schema-mapping.csv` | ECS mapping per source, plus golden samples (two per source, labeled before parsing) |
| `quality.csv` | Health checks and their alerts |
| `recovery.md` | Outage test results, and what loss you accept |
| `storage.md` | Retention with reasons, a tested hold, snapshots, a verified restore |
| `cost.md` | Every volume labeled measured, estimated, or assumed |
| `ai-use.md` | What AI drafted, what it got wrong, how you found out |
| Decision log | Your key decisions, one page |

3. Check it: `python3 check_package.py <your-folder>`. Try `draft-with-mistakes/` too.
4. Hand in the folder, the checker output, and the decision log.

**Rubric:** the same six questions as every stage, each scored 0, 1, or 2.

## About this kit

- `../stage5-project-brief.md`: brief and hand-in checklist.
- `stage5-example/`: the ExampleVet worked example, assembled from the real outputs of P5-V1 to P5-V8 (plus `normalize_v3.py` and 22 golden samples built for this package). Passes all checks.
- `draft-with-mistakes/`: the same package with nine typical mistakes. Fix it until the checker passes, and explain each fix.
- `check_package.py` (+ `attack_map.py`): checks structure, cross-references and evidence, not quality.
- `check-run1.txt`, `check-run2.txt`, `check-draft-run1.txt`, `check-draft.txt`: reference runs.

Data (not bundled):

```bash
mkdir -p data
curl -L -o data/enterprise-attack.json https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json
curl -L -o data/ecs_flat.yml https://raw.githubusercontent.com/elastic/ecs/v9.5.0/generated/ecs/ecs_flat.yml
pip install pyyaml
python3 check_package.py stage5-example --today 2026-11-03
```

Without the data files, the ATT&CK and ECS checks are skipped with a WARN.

## You're done when

- [ ] The checker passes.
- [ ] Every planned source has a mapping and golden samples.
- [ ] Every number is labeled.

## If it doesn't work

- **A planned source has no parser.** The worked example had the same gap: two sources were never parsed. Add them, with golden samples first.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
