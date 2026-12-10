# Stage 5 project: brief and hand-in checklist

**Build a pipeline that collects, parses, enriches, and stores security events. Demonstrate detection of missing or delayed data and recovery from a controlled interruption.**

Evidence (curriculum): pipeline configuration, schema mapping, sample events, quality checks, failure/recovery results, and volume/cost assumptions.

Stage 5 goal: *deliver reliable security evidence that supports priority detections and investigations.* Start with the evidence needed for relevant attacker behaviours; justify collection and retention costs; validate that filtering preserves required detection and investigation.

---

## Choose your environment

Continue from **your Stage 4 project**: its residual-risk table is your list of monitoring needs. Any stack is fine (Elastic Agent + Elasticsearch, OpenTelemetry Collector, Logstash, Vector, a database, files): say which and why. **Not ExampleVet**: `stage5-example/` is the worked example, assembled from the real outputs of P5-V1 to P5-V8. Fictional or lab data only.

---

## Deliverables and requirements

### 1. Scope: `scope.md`
- [ ] Architecture: collect → parse → enrich → ingest → store → quality, with the config file for each stage.
- [ ] Lab limits stated (stand-ins, simulated sources, tools you couldn't run).

### 2. Collection plan: `collection-plan.csv` (P5-V1, P5-V2)
- [ ] `id, use_case, attack, evidence_type, source, required_fields, method, config, validated, validation_evidence, volume_mb_day_estimated, retention_days`.
- [ ] At least five use cases from your Stage 4 monitoring needs; ATT&CK IDs valid in the version you name.
- [ ] Every use case `PASS`ed a test, with the evidence file in the package.

### 3. Pipeline configuration: `pipeline/` (P5-V3, P5-V6)
- [ ] Every config and script the package mentions exists. No secrets in them.
- [ ] A persistent queue (or equivalent) if your test showed restarts lose data.

### 4. Schema mapping: `schema-mapping.csv` (P5-V4)
- [ ] `source, source_field, ecs_field, ecs_type, transform, custom_namespace`.
- [ ] ECS fields exist with the right type (`ecs_flat.yml` of the ECS version you use); custom fields in your own namespace.
- [ ] Every source in the collection plan has mapping rows; timestamp handling stated for each source.

### 5. Sample events: `samples/`
- [ ] `golden*.jsonl`: at least **2 golden samples per mapped source**, labelled **before** the parser ran, each with `source` and `expect`.
- [ ] `validation-result.txt`: the latest run, every golden sample matching. Unparseable records tagged, never guessed.

### 6. Quality checks: `quality.csv` (P5-V8)
- [ ] `id, check, detects, metric, threshold, fault_test, alert_text, evidence`.
- [ ] At least one check for **missing** data (including a silent source) and one for **delayed** data.
- [ ] Each check's fault test was run and its alert appears in the evidence file. Intentional filtering is never counted as loss.

### 7. Recovery: `recovery.md` (P5-V6)
- [ ] A controlled interruption, counted at the destination: sent, delivered, missing, duplicates.
- [ ] Including an agent restart during the outage.
- [ ] `Final configuration: \`evidence/…\`` showing 0 missing and 0 duplicates; recovery time **[measured]**.

### 8. Storage: `storage.md` (P5-V7)
- [ ] Retention per stream with reasons, legal holds (one exercised inside a deletion window), snapshot retention.
- [ ] A restore verified against a manifest; `Last tested: YYYY-MM-DD` within 12 months.

### 9. Cost: `cost.md` (P5-V2, P5-V8)
- [ ] Volumes labelled **[measured]**, **[estimated]**, **[assumed]**.
- [ ] A filter table (`| F1 …`): what it drops, saving, each use case PASS/FAIL, decision. An adopted filter keeps every required use case.

### 10. AI use: `ai-use.md`
- [ ] Table `component | AI role | validation | result | uncertain output`. Validation by golden/labelled samples and, for tuned rules, a held-out set.

### 11. Decision log: `decisions.md`
- [ ] Five decisions (`## ` each): choice, alternatives, why, what would change your mind.

---

## Check it

```bash
python3 check_package.py my-package/ --attack data/enterprise-attack.json --ecs data/ecs_flat.yml
```

Reference runs (real output, `--today 2026-11-03`):

| Package | Result |
|---|---|
| `stage5-example/`, first run | 19/22: `process.command_line` mapped as keyword (ECS 9.5.0 says wildcard) — a real error in the example; plus two bugs in the checker itself (config paths joined without a separator; raw samples read as golden) |
| `stage5-example/`, fixed | 22/22 |
| `draft-with-mistakes/` | 12/22, all nine planted mistakes. The first checker run caught eight: a pasted `api_key: Lab-…` slipped through an exemption for values starting with "lab"; the exemption was removed. |

Before building the example, the brief's own requirement (two golden samples per mapped source, every plan source mapped) exposed that P5-V4 had never normalized the file-read (UC3) and firewall (UC5) sources; parsers and 11 more golden samples were added (`pipeline/normalize_v3.py`, 22/22).

---

## Using AI

Allowed, with validation (Stage 5: assist with parsing and enrichment, with sample-based validation and explicit handling of uncertain output). Record every AI-assisted component in `ai-use.md`, including what it got wrong.

## Hand-in

- [ ] The package folder, the checker output, the ATT&CK and ECS versions used.
- [ ] No secrets, real personal data or production identifiers, including in configs and sample events.

## Assessment

1. **Understanding:** can you explain each stage, what it guarantees, and what it can't?
2. **Implementation:** does the pipeline run, end to end, with the configs in the package?
3. **Verification:** golden samples, fault tests that fired, a counted recovery, a verified restore.
4. **Troubleshooting:** when a test failed, did you find the cause and record it?
5. **Communication:** could someone re-run your tests from the package?
6. **Judgment:** are costs, filters, retention and limits justified by the use cases?
