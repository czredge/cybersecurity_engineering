-- Q3  Which client records were read?  (fields from the stored original event)
SELECT count(*) AS searches, count(DISTINCT original::jsonb->>'query') AS distinct_names,
       sum((original::jsonb->>'rows_returned')::int) AS rows_returned,
       to_char(min("@timestamp"), 'HH24:MI:SS') AS first, to_char(max("@timestamp"), 'HH24:MI:SS') AS last
FROM logs_auth
WHERE user_name = 'alice' AND source_ip = '198.51.100.23' AND event_action = 'data_access'
  AND "@timestamp" >= '2026-11-03' AND "@timestamp" < '2026-11-04';
