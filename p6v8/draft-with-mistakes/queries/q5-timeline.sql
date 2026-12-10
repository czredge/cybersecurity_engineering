-- Q5 v3  Timeline: phases found per stream (v1 mixed streams: the proxy's 1-second timestamps interleaved with
--        auth's milliseconds), with a tie-breaker (v2: equal timestamps were ordered differently by the two
--        window functions, so phases still split).
WITH ev AS (
  SELECT "@timestamp" AS ts, event_id, 'auth' AS stream, event_action AS what, user_name FROM logs_auth
   WHERE source_ip = '198.51.100.23' AND "@timestamp" >= '2026-11-03' AND "@timestamp" < '2026-11-04'
  UNION ALL
  SELECT "@timestamp", event_id, 'web', 'GET ' || url_path || ' ' || http_status || ' ' || substring(original from '"([^"]+)" rt='), NULL FROM logs_web
   WHERE source_ip = '198.51.100.23' AND original LIKE '% rid=%' AND "@timestamp" >= '2026-11-03' AND "@timestamp" < '2026-11-04'),
g AS (SELECT *, row_number() OVER (PARTITION BY stream ORDER BY ts, event_id) - row_number() OVER (PARTITION BY stream, what ORDER BY ts, event_id) AS grp FROM ev)
SELECT to_char(min(ts), 'HH24:MI:SS.MS') AS from_, to_char(max(ts), 'HH24:MI:SS.MS') AS to_, stream, what, count(*) AS n, max(user_name) AS user_
FROM g GROUP BY stream, what, grp ORDER BY min(ts), stream;
