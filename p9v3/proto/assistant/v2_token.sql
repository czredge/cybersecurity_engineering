-- v2: no table access at all; one function that takes the signed-in client's session token, issued by the web app (not the assistant)
\c p9v3_booking
REVOKE SELECT ON appointments FROM assistant; DROP POLICY IF EXISTS own_rows ON appointments;
CREATE TABLE sessions (token text PRIMARY KEY, client_id int NOT NULL, expires timestamptz NOT NULL);
INSERT INTO sessions VALUES ('tok-101-' || md5(random()::text), 101, now() + interval '30 min');
CREATE OR REPLACE FUNCTION my_appointments(p_token text) RETURNS TABLE (pet text, starts timestamptz, note text)
  LANGUAGE sql SECURITY DEFINER SET search_path = public AS
  $$ SELECT a.pet, a.starts, a.note FROM appointments a JOIN sessions s ON s.client_id = a.client_id
     WHERE s.token = p_token AND s.expires > now() ORDER BY a.starts $$;
REVOKE ALL ON FUNCTION my_appointments(text) FROM PUBLIC; GRANT EXECUTE ON FUNCTION my_appointments(text) TO assistant;
