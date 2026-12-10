# Triage worksheet: assess an alert and explain the disposition

Alert · raised · rule · rule severity · entity · host

1. **Validate:** what raw evidence shows it happened? (query/file, count)  If none → inconclusive, escalate or fix the data.
2. **Context:** asset criticality · account history · intel (sources, confidence, age) · change records · test register (window **and** markers) · known false positives in the detection record.
3. **Disposition:** true positive · benign true positive (real, authorised/expected) · false positive (rule wrong) · inconclusive. Give the reason in one sentence.
4. **Severity** (impact if true) and **confidence**, then priority = severity × asset criticality × confidence.
5. **What would change this disposition?**
6. **Next action** + references; group alerts that are one incident.
