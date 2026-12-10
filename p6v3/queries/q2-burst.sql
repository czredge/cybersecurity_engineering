-- Q2  What did 198.51.100.23 do with alice's account, second by second?  (date histogram)
SELECT to_char(date_trunc('second', "@timestamp"), 'HH24:MI:SS') AS second,
       count(*) FILTER (WHERE event_action = 'login_failure') AS fail,
       count(*) FILTER (WHERE event_action = 'login_success') AS ok,
       count(*) FILTER (WHERE event_action = 'data_access') AS reads
FROM logs_auth
WHERE source_ip = '198.51.100.23' AND "@timestamp" >= '2026-11-03' AND "@timestamp" < '2026-11-04'
GROUP BY 1 ORDER BY 1;
