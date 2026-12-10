# P6-V3 worksheet: answer an investigation question from collected data

1. **Write the question** before the first query: who/what, when, from where, what was affected.
2. **Narrow:** start from the entity you know (a user, a host, an address) over a wide, bounded time range. Group by the field that separates normal from new.
3. **Aggregate:** histogram by time; count by action. Rates tell you person or script.
4. **Pivot:** take what you found (an address, a session, a hash) into every stream. Check one count against an independent stream: do they agree? If not, find out why before going on.
5. **Timeline:** merge streams into phases. Watch timestamp precision and ties (always add a tie-breaker).
6. **Scope:** other accounts, other hosts, activity afterwards. Check where each row comes from (test data, generated data, duplicates).
7. **Answer:** one paragraph, then a claims table: claim → query file → output file. Confidence and gaps, and which gaps go back to the collection plan.
8. **Speed:** bound every query by time; widen deliberately. Save queries so someone else can re-run them (`run_all.py`).
