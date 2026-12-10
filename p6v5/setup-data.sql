-- setup-data.sql (LAB ONLY): load the two tenants and three cases. Run as postgres after setup.sh, from this folder.
\copy siem.events (tenant, ts, user_name, source_ip, action, original, synthetic) from out/north-events.tsv
\copy siem.events (tenant, ts, user_name, source_ip, action, original, synthetic) from out/south-events.tsv
INSERT INTO siem.cases VALUES ('INC-0042','north','alice account takeover','contained','analyst_north','2026-11-03 10:05-05'),
  ('INC-0043','north','backup deletion test','closed','analyst_north','2026-11-03 11:00-05'), ('INC-S007','south','phishing report, dana','open','analyst_south','2026-11-03 09:10-05');
