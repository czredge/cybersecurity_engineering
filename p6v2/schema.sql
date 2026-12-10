-- storage + case management (PostgreSQL 16, lab stand-in for Elasticsearch indices and Elastic Security cases)
CREATE TABLE IF NOT EXISTS events (
  id bigserial PRIMARY KEY, trace text, ts timestamptz, event_dataset text,
  user_name text, source_ip inet, source_port int, host_name text,
  user_privileged boolean, user_status text, original text,
  written_ts timestamptz, observed_ts timestamptz, processed_ts timestamptz, stored_ts timestamptz DEFAULT clock_timestamp());
CREATE INDEX IF NOT EXISTS events_user_ts ON events (user_name, ts);
CREATE TABLE IF NOT EXISTS alerts (id bigserial PRIMARY KEY, rule text, event_id bigint UNIQUE REFERENCES events, alert_ts timestamptz DEFAULT clock_timestamp());
CREATE TABLE IF NOT EXISTS cases (id bigserial PRIMARY KEY, title text, entity text, status text DEFAULT 'open', opened_ts timestamptz DEFAULT clock_timestamp());
CREATE TABLE IF NOT EXISTS case_items (case_id bigint REFERENCES cases, alert_id bigint UNIQUE REFERENCES alerts, added_ts timestamptz DEFAULT clock_timestamp(), note text);
