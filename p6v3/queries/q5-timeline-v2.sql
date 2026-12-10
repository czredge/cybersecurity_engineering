-- Q5 v2  Timeline: phases are found per stream, then merged. v1 found them across streams, and the web proxy's
--        1-second timestamps interleaved with auth's milliseconds and broke every phase into pieces.
WITH ev AS (
  SELECT "@timestamp" AS ts, 'auth' AS stream, event_action AS what, user_name FROM logs_auth
   WHERE source_ip = '198.51.100.23' AND "@timestamp" >= '2026-11-03' AND "@timestamp" < '2026-11-04'
  UNION ALL
  SELECT "@timestamp", 'web', 'GET ' || url_path || ' ' || http_status || ' ' || substring(original from '"([^"]+)" rt='), NULL FROM logs_web
   WHERE source_ip = '198.51.100.23' AND original LIKE '% rid=%' AND "@timestamp" >= '2026-11-03' AND "@timestamp" < '2026-11-04'),
g AS (SELECT *, row_number() OVER (PARTITION BY stream ORDER BY ts) - row_number() OVER (PARTITION BY stream, what ORDER BY ts) AS grp FROM ev)
SELECT to_char(min(ts), 'HH24:MI:SS.MS') AS from_, to_char(max(ts), 'HH24:MI:SS.MS') AS to_, stream, what, count(*) AS n, max(user_name) AS user_
FROM g GROUP BY stream, what, grp ORDER BY min(ts), stream;
