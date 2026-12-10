-- fix-view.sql: the summary view ran with its owner's rights, and table owners bypass row-level security,
-- so manager_north saw south's cases (test D5 / A7). FORCE applies the tenant policies to the owner too;
-- inside the view, current_user is still the caller, so the policy picks the caller's tenant.
ALTER TABLE siem.events FORCE ROW LEVEL SECURITY;
ALTER TABLE siem.cases  FORCE ROW LEVEL SECURITY;
