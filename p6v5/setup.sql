-- setup.sql (LAB ONLY): roles, tenant boundaries, least privilege, audit log. Run as postgres.
-- Passwords come from psql variables (-v), never from this file.
CREATE ROLE platform_owner NOLOGIN;
CREATE SCHEMA siem AUTHORIZATION platform_owner;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
SET ROLE platform_owner;
CREATE TABLE siem.events (id bigserial PRIMARY KEY, tenant text NOT NULL, ts timestamptz NOT NULL, user_name text, source_ip inet,
  action text, original text, synthetic boolean NOT NULL DEFAULT false);
CREATE TABLE siem.cases (id text PRIMARY KEY, tenant text NOT NULL, title text, status text, assignee text, opened timestamptz);
CREATE TABLE siem.role_tenant (role_name text PRIMARY KEY, tenant text NOT NULL);
CREATE TABLE siem.audit_log (id bigserial PRIMARY KEY, ts timestamptz DEFAULT clock_timestamp(), actor text, key_id text,
  request text, decision text, rows_returned int);
CREATE TABLE siem.api_keys (key_id text PRIMARY KEY, key_sha256 text NOT NULL, role_name text NOT NULL, expires date NOT NULL, revoked boolean DEFAULT false);
-- tenant boundary: a row is visible only to roles mapped to its tenant
ALTER TABLE siem.events ENABLE ROW LEVEL SECURITY;
ALTER TABLE siem.cases  ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_events ON siem.events USING (tenant = (SELECT tenant FROM siem.role_tenant WHERE role_name = current_user));
CREATE POLICY tenant_cases  ON siem.cases  USING (tenant = (SELECT tenant FROM siem.role_tenant WHERE role_name = current_user));
-- management summary (counts only)
CREATE VIEW siem.case_summary AS SELECT tenant, status, count(*) AS cases FROM siem.cases GROUP BY 1, 2;
RESET ROLE;
-- login roles
CREATE ROLE ingest_north  LOGIN PASSWORD :'pw_ingest_north';
CREATE ROLE analyst_north LOGIN PASSWORD :'pw_analyst_north';
CREATE ROLE analyst_south LOGIN PASSWORD :'pw_analyst_south';
CREATE ROLE manager_north LOGIN PASSWORD :'pw_manager_north';
CREATE ROLE auditor       LOGIN PASSWORD :'pw_auditor';
CREATE ROLE api_gateway   LOGIN NOINHERIT PASSWORD :'pw_api_gateway';
GRANT analyst_north, analyst_south, manager_north TO api_gateway;   -- NOINHERIT: no rights until it SET ROLEs per request
INSERT INTO siem.role_tenant VALUES ('ingest_north','north'), ('analyst_north','north'), ('analyst_south','south'), ('manager_north','north');
GRANT USAGE ON SCHEMA siem TO ingest_north, analyst_north, analyst_south, manager_north, auditor, api_gateway;
GRANT SELECT ON siem.role_tenant TO ingest_north, analyst_north, analyst_south, manager_north;
GRANT INSERT ON siem.events TO ingest_north;  GRANT USAGE ON SEQUENCE siem.events_id_seq TO ingest_north;
CREATE POLICY ingest_events ON siem.events FOR INSERT TO ingest_north WITH CHECK (tenant = 'north');
GRANT SELECT ON siem.events TO analyst_north, analyst_south;
GRANT SELECT, UPDATE (status, assignee) ON siem.cases TO analyst_north, analyst_south;
GRANT SELECT ON siem.case_summary TO manager_north;
GRANT SELECT ON siem.api_keys TO api_gateway;
GRANT INSERT ON siem.audit_log TO api_gateway; GRANT USAGE ON SEQUENCE siem.audit_log_id_seq TO api_gateway;
GRANT SELECT ON siem.audit_log TO auditor;
