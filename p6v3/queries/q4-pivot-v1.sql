-- Q4 v1  Pivot: did 198.51.100.23 touch anything else?  (first version)
SELECT 'auth' AS stream, count(*) FROM logs_auth WHERE source_ip = '198.51.100.23'
UNION ALL SELECT 'web', count(*) FROM logs_web WHERE source_ip = '198.51.100.23'
UNION ALL SELECT 'web /search', count(*) FROM logs_web WHERE source_ip = '198.51.100.23' AND url_path = '/search'
UNION ALL SELECT 'dns', count(*) FROM logs_dns WHERE source_ip = '198.51.100.23';
