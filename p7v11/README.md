# P7-V11 · Stage 7 Project

Stage 7 · Detection Engineering · Lesson 82 of 98

*Your Stage 7 portfolio project: build and test your own detections, indicator-based and behavior-based.*

**Book and video:** chapter P7-V11 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Build and test your own detections, indicator-based and behavior-based, and compare them.

## Before you start

Your Stage 7 labs. Time: about 20 to 25 hours.

## Files

In this folder:

- `attack-ids-v20.tsv`
- `check-draft-run1.txt`
- `check-draft-run2.txt`
- `check-run1.txt`
- `check-run2.txt`
- `check-run3.txt`
- `check-run4.txt`
- `check_package.py`
- `check_package_v1.py`
- `detection-template.yaml`
- `draft-with-mistakes/` (27 files)
- `stage7-example/` (27 files)

## Steps

1. Read the brief, and pick three to five detections, at least one of them indicator-based.
2. Build the package:

| Deliverable | What it contains |
| --- | --- |
| Scope | Environment, data, and ATT&CK version |
| Detection records | Every field of the required record, numbers marked measured, estimated, or assumed |
| Tests and evidence | Labeled positive and negative tests; each cites an evidence file that names it |
| Comparison | The same cases run through indicator and behavior detections |
| Coverage summary | From a live check |
| Value note | Measured before and after |
| AI use record | What AI did, and what the runs caught |

3. Run the kit's checker on your package, and on the draft with planted mistakes.
4. Hand in the package, the checker output, and your ATT&CK version. No secrets; reserved domains and addresses only.

**Rubric:** the same six questions as every stage, each scored 0, 1, or 2.

## About this kit

- `../stage7-project-brief.md`: the brief and hand-in checklist.
- `detection-template.yaml`: the required detection record.
- `check_package.py`: checks a package (`python3 check_package.py PACKAGE --today YYYY-MM-DD`). Needs PyYAML.
  - `check_package_v1.py` is the first version. It passed a comparison with no indicator limitations.
- `attack-ids-v20.tsv`: ATT&CK Enterprise v20 technique IDs, names and revocations, extracted from MITRE's attack-stix-data (ATT&CK terms of use apply).
- `stage7-example/`: worked example. Five detections (four behaviour, one indicator), tests, the indicator-vs-behaviour experiment (`tests/compare.py`, needs the P5-V7 store), coverage, value and AI use.
- `draft-with-mistakes/`: the example with 11 planted mistakes.
- `check-*.txt`: real checker runs (see the brief).

Fictional data only. Background events are generated; INC-0042 and the Stage 5 check are real lab events.

## You're done when

- [ ] The checker passes.
- [ ] Every non-pass result has its reason: accepted false positive, blind spot by design, or unknown.
- [ ] The comparison is run, not argued.

## If it doesn't work

- **Records aren't valid YAML.** Quote notes inside lists.
- **A test cites evidence that doesn't name it.** Cite the run that does.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
