# Investigation worksheet: reconstruct an incident

1. **Sources:** for each source, its time format, time zone, precision, and what identifies the actor (user, PID, key, address).
2. **Normalise** every event to UTC, keeping the source file and line.
3. **Pivots:** write each join you make and why it holds (same PID, same second plus the same argument, same key ID…).
4. **Timeline:** time · phase · what · evidence · confidence (exact / upper bound / ± precision).
5. **Findings:** account, method, persistence, data, evasion. Say how each is known.
6. **Gaps:** what you can't see, and blind periods (e.g. after logging was stopped).
7. **Check:** if you have an answer key or a second analyst, compare and record the misses.
