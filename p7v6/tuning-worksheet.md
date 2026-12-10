# Tuning worksheet: tune a noisy rule and explain the tradeoff

1. **Freeze the tests first.** Positive cases (real incidents + labelled fixtures) and a noise baseline. Don't add tests after you see which versions pass.
2. **Find what makes the noise.** Group the alerts by user, source, time, and number of failures. Dedupe only if the noise really is duplicates.
3. **One change per version.** For each one, record the noise per day, the tests passed, what it gave up, and why you kept or rejected it.
4. **Prefer narrow conditions over blanket exclusions.** For every exclusion, write down who becomes invisible because of it.
5. **Write the tradeoff into the spec.** Accepted blind spots go there too, along with where else they're covered (or that they aren't).
6. **Maintenance triggers.** List the data changes that would silently break the logic (proxy/NAT, parser, field rename, new access path), and add a data check for each.
7. **Duplicates across rules.** Decide the case key (e.g. source + 30 min) so one incident is one case.

| Version | Change | Noise/day | Tests | Gave up | Decision + reason |
|---|---|---|---|---|---|
| | | | | | |
