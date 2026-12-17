-- SQL Server (T-SQL) version of Member 3's event totality rule (every EVENT has exactly one
-- matching subtype row). Converted from the PostgreSQL original for the team's common DBMS.
--
-- PostgreSQL could check this at COMMIT with a DEFERRABLE constraint trigger. SQL Server has no
-- deferred triggers, and an event must be inserted before its subtype row, so the rule is split:
--   1. These triggers stop a subtype row being deleted or moved away while its event still
--      exists (that would leave an event with no subtype).
--   2. A brand-new event without a subtype row is caught by integrity check C1
--      (11_integrity_checks.sql) and the view dbo.event_without_subtype; load each event and its
--      subtype row in one transaction.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

CREATE VIEW dbo.event_without_subtype AS
SELECT e.event_id, e.event_type
FROM dbo.[event] e
WHERE NOT EXISTS (SELECT 1 FROM dbo.acquisition a WHERE a.event_id = e.event_id AND e.event_type = 'ACQUISITION')
  AND NOT EXISTS (SELECT 1 FROM dbo.loan l WHERE l.event_id = e.event_id AND e.event_type = 'LOAN')
  AND NOT EXISTS (SELECT 1 FROM dbo.restoration r WHERE r.event_id = e.event_id AND e.event_type = 'RESTORATION');
GO

CREATE TRIGGER dbo.acquisition_subtype_total ON dbo.acquisition AFTER UPDATE, DELETE AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM deleted d JOIN dbo.event_without_subtype v ON v.event_id = d.event_id)
        THROW 51000, 'event has no matching subtype row (acquisition removed)', 1;
END;
GO

CREATE TRIGGER dbo.loan_subtype_total ON dbo.loan AFTER UPDATE, DELETE AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM deleted d JOIN dbo.event_without_subtype v ON v.event_id = d.event_id)
        THROW 51000, 'event has no matching subtype row (loan removed)', 1;
END;
GO

CREATE TRIGGER dbo.restoration_subtype_total ON dbo.restoration AFTER UPDATE, DELETE AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM deleted d JOIN dbo.event_without_subtype v ON v.event_id = d.event_id)
        THROW 51000, 'event has no matching subtype row (restoration removed)', 1;
END;
GO
