# The same questions in Elastic query languages (NOT RUN: Elastic wasn't reachable from this lab)

Translations for comparison, assuming ECS field names in `logs-*` data streams. Check them against your own Elastic version before use.

**Q1 sources (ES|QL)**
```
FROM logs-auth-*
| WHERE user.name == "alice" AND @timestamp >= NOW() - 120 days
| STATS events = COUNT(*), first_seen = MIN(@timestamp) BY source.ip
| SORT first_seen DESC
| LIMIT 5
```

**Q2 per-second histogram (ES|QL)**
```
FROM logs-auth-*
| WHERE source.ip == "198.51.100.23" AND @timestamp >= "2026-11-03" AND @timestamp < "2026-11-04"
| STATS n = COUNT(*) BY second = BUCKET(@timestamp, 1 second), event.action
| SORT second
```

**Pivot in the search bar (KQL)**: `source.ip : "198.51.100.23"`

**The pattern itself (EQL)**: failures then a success for one user within a minute
```
sequence by user.name with maxspan=1m
  [authentication where event.outcome == "failure"] with runs=5
  [authentication where event.outcome == "success"]
```
