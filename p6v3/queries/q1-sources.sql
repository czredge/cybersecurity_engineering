-- Q1  Where does alice normally log in from, and what's new?  (search + aggregation, 120 days)
SELECT host(source_ip) AS source, count(*) AS events,
       count(*) FILTER (WHERE event_action = 'login_failure') AS failures,
       count(*) FILTER (WHERE event_action IN ('login_success', 'ssh_login')) AS successes,
       to_char(min("@timestamp"), 'YYYY-MM-DD HH24:MI') AS first_seen
FROM logs_auth
WHERE user_name = 'alice' AND "@timestamp" >= now() - interval '120 days'
GROUP BY 1 ORDER BY min("@timestamp") DESC LIMIT 5;
