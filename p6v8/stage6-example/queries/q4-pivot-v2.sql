-- Q4 v2  Pivot, fixed: each web request is stored twice (proxy line + app line, and the stream has no
--        source field to tell them apart), so count proxy lines only (they carry rid=); bound the time range.
SELECT 'auth' AS stream, count(*) FROM logs_auth WHERE source_ip = '198.51.100.23' AND "@timestamp" >= now() - interval '120 days'
UNION ALL SELECT 'web requests', count(*) FROM logs_web WHERE source_ip = '198.51.100.23' AND original LIKE '% rid=%' AND "@timestamp" >= now() - interval '120 days'
UNION ALL SELECT 'web /search', count(*) FROM logs_web WHERE source_ip = '198.51.100.23' AND original LIKE '% rid=%' AND url_path = '/search' AND "@timestamp" >= now() - interval '120 days'
UNION ALL SELECT 'dns', count(*) FROM logs_dns WHERE source_ip = '198.51.100.23' AND "@timestamp" >= now() - interval '120 days';
