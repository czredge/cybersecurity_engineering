#!/usr/bin/env bash
# perf.sh: the same question with and without a time range. Counts partitions scanned and times 5 runs each (median).
P="psql -h 127.0.0.1 -p 5544 -U postgres -At"
run() { # $1 label, $2 where
  parts=$($P -c "EXPLAIN SELECT count(*) FROM logs_web WHERE source_ip = '198.51.100.23' $2" | grep -c "Seq Scan on logs_web_")
  ms=$(for i in 1 2 3 4 5; do $P -c "EXPLAIN (ANALYZE, TIMING OFF) SELECT count(*) FROM logs_web WHERE source_ip = '198.51.100.23' $2" | grep "Execution Time" | grep -o "[0-9.]*"; done | sort -n | sed -n 3p)
  n=$($P -c "SELECT count(*) FROM logs_web WHERE source_ip = '198.51.100.23' $2")
  printf "%-34s partitions scanned %3s   median %7s ms   rows %s\n" "$1" "$parts" "$ms" "$n"
}
run "no time range" ""
run "last 120 days" "AND \"@timestamp\" >= now() - interval '120 days'"
run "incident day (2026-11-03)" "AND \"@timestamp\" >= '2026-11-03' AND \"@timestamp\" < '2026-11-04'"
