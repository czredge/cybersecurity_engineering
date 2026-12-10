-- v1: row-level security keyed on a session setting the application sets per request
\c p9v3_booking
ALTER TABLE appointments ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_rows ON appointments FOR SELECT TO assistant USING (client_id = current_setting('app.client_id')::int);
GRANT SELECT ON appointments TO assistant;
