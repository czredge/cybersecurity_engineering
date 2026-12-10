# P7-V2 worksheet: normalise and assess a small intelligence feed

1. **Sources:** at least two, in different formats. For each: who produces it, how they collect, licence and sharing label (TLP), update rate.
2. **Normalise** (`normalize.py`): one schema (type, value, source, first/last seen, valid until, confidence, TLP, context). Refang, work out types, lowercase hashes and domains, take hosts out of URLs, and **reject invalid values with the reason** (keep the reject list).
3. **Merge and assess** (`assess.py`), per indicator:
   - provenance: independent sources (a list that copies others isn't a second source);
   - confidence: per source, and whether sources disagree;
   - freshness: last seen and expiry;
   - context: what it did, when, against whom;
   - safety: your own assets, your allow-list, values that match everything (empty-file hashes, private ranges, shared hosting).
   Decide alert / watch / discard, with reasons.
4. **Match** (`match.py`) the survivors against your telemetry. Domains: cover subdomains. For each hit: when, which source, real or test data, and what the intelligence adds to the investigation.
5. **Count what the discards would have matched**: that's the false-alert cost you avoided.
