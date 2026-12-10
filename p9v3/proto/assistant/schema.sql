-- C07 prototype (LAB): the booking data the assistant may read. Fictional rows.
DROP DATABASE IF EXISTS p9v3_booking; CREATE DATABASE p9v3_booking;
\c p9v3_booking
CREATE TABLE appointments (id int PRIMARY KEY, client_id int NOT NULL, pet text, starts timestamptz, note text);
INSERT INTO appointments VALUES (1, 101, 'Biscuit (dog)', '2027-03-02 09:00+00', 'vaccination'),
  (2, 101, 'Biscuit (dog)', '2027-03-20 15:30+00', 'check-up'), (3, 202, 'Mochi (cat)', '2027-03-03 11:00+00', 'dental'),
  (4, 303, 'Pip (rabbit)', '2027-03-04 10:00+00', 'nail trim');
DROP ROLE IF EXISTS assistant; CREATE ROLE assistant LOGIN PASSWORD 'lab-only';
