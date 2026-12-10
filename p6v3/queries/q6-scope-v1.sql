-- Q6  Scope: other accounts tried from 198.51.100.23, and alice's activity after the burst (any source).
SELECT 'accounts tried from 198.51.100.23' AS check_, string_agg(DISTINCT user_name, ', ') AS result FROM logs_auth
 WHERE source_ip = '198.51.100.23' AND "@timestamp" >= now() - interval '120 days'
UNION ALL
SELECT 'alice events after 09:56:46', count(*)::text FROM logs_auth
 WHERE user_name = 'alice' AND "@timestamp" > '2026-11-03 09:56:46-05' AND "@timestamp" < '2026-11-04'
UNION ALL
SELECT 'searches with a user-agent other than python-requests', count(*)::text FROM logs_web
 WHERE source_ip = '198.51.100.23' AND original LIKE '% rid=%' AND original NOT LIKE '%python-requests%';
