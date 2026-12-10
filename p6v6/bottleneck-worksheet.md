# P6-V6 worksheet: diagnose an ingestion bottleneck

1. **Baseline.** Note hardware (cores, RAM, disk), versions, and the normal event rate.
2. **Stepped load** (`loadgen.py` via `step.sh`): hold each rate long enough to see a trend (20–30 s here).
3. **Per stage** (`monitor.py`): rate in vs rate out, backlog, p95 lag, CPU per process (include the database). The bottleneck is the first stage whose rate falls below its input while its backlog grows. Low CPU there means it's waiting (I/O, network, locks, connections), not computing.
4. **Profile before changing anything** (`python3 -m cProfile -o out.pstats ...`). Fix the biggest cost only, then measure again.
5. **Check the books** (`reconcile.py`): written vs stored, missing and duplicates, including across restarts and upgrades.
6. **Capacity statement:** sustained rate with lag under target, on stated hardware; what saturates next; bytes per event and disk headroom.
7. **Alerts** (`ops_check.py`): lag, backlog growth (with a size floor), stage behind, disk headroom. Run them on a healthy run too: they must stay quiet.
