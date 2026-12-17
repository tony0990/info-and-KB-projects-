/*
  Member 5 constraint checks for 01_schema.sql.
  Run in the project database after 01_schema.sql. Every marked INSERT must fail.
  The setup and test rows are rolled back at the end; no permanent data is added.
*/

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SET NOCOUNT ON;
SET XACT_ABORT OFF;

BEGIN TRANSACTION;

INSERT INTO dbo.location(location_id, name, location_type)
VALUES (99001, N'Test location', 'CITY');

INSERT INTO dbo.party(party_id, name, party_type)
VALUES (99001, N'Test person', 'PERSON'),
       (99002, N'Test museum', 'INSTITUTION'),
       (99003, N'Test family', 'FAMILY');

INSERT INTO dbo.person(party_id, party_type, birth_year, death_year)
VALUES (99001, 'PERSON', 1900, 1970);

INSERT INTO dbo.institution(party_id, party_type, institution_type, location_id)
VALUES (99002, 'INSTITUTION', 'MUSEUM', 99001);

INSERT INTO dbo.museum_object(object_id, accession_no, title)
VALUES (99001, N'TEST-99001', N'Test object');

INSERT INTO dbo.[event](event_id, object_id, event_type, year_from, year_to)
VALUES (99001, 99001, 'ACQUISITION', 1930, 1930),
       (99002, 99001, 'LOAN', 1931, 1931),
       (99003, 99001, 'ACQUISITION', 1932, 1932);

INSERT INTO dbo.acquisition(event_id, event_type, object_id, method, to_party_id)
VALUES (99001, 'ACQUISITION', 99001, 'PURCHASE', 99002),
       (99003, 'ACQUISITION', 99001, 'GIFT', 99002);

/* 1. A PERSON subtype row cannot point at an INSTITUTION party. */
BEGIN TRY
    INSERT INTO dbo.person(party_id, party_type) VALUES (99002, 'PERSON');
    PRINT 'FAIL: party subtype mismatch was accepted';
END TRY
BEGIN CATCH
    PRINT CONCAT('PASS 1 - subtype type enforced: ', ERROR_MESSAGE());
END CATCH;

/* 2. An event date range cannot run backwards. */
BEGIN TRY
    INSERT INTO dbo.[event](event_id, object_id, event_type, year_from, year_to)
    VALUES (99004, 99001, 'RESTORATION', 1937, 1935);
    PRINT 'FAIL: reversed event years were accepted';
END TRY
BEGIN CATCH
    PRINT CONCAT('PASS 2 - event year range enforced: ', ERROR_MESSAGE());
END CATCH;

/* 3. An ACQUISITION subtype cannot point at a LOAN supertype event. */
BEGIN TRY
    INSERT INTO dbo.acquisition(event_id, event_type, object_id, method, to_party_id)
    VALUES (99002, 'ACQUISITION', 99001, 'PURCHASE', 99002);
    PRINT 'FAIL: mismatched event subtype was accepted';
END TRY
BEGIN CATCH
    PRINT CONCAT('PASS 3 - event subtype FK enforced: ', ERROR_MESSAGE());
END CATCH;

/* 4. An object cannot be its own parent fragment. */
BEGIN TRY
    UPDATE dbo.museum_object
    SET parent_object_id = object_id
    WHERE object_id = 99001;
    PRINT 'FAIL: self-parent object was accepted';
END TRY
BEGIN CATCH
    PRINT CONCAT('PASS 4 - recursive self-parent check enforced: ', ERROR_MESSAGE());
END CATCH;

/* 5. An ownership claim must name an owner and must not target an event. */
BEGIN TRY
    INSERT INTO dbo.[source](source_id, title) VALUES (99001, N'Test source');
    INSERT INTO dbo.claim(claim_id, source_id, object_id, claim_type, confidence, event_id)
    VALUES (99001, 99001, 99001, 'OWNERSHIP', 'PROBABLE', 99001);
    PRINT 'FAIL: invalid claim target was accepted';
END TRY
BEGIN CATCH
    PRINT CONCAT('PASS 5 - claim target check enforced: ', ERROR_MESSAGE());
END CATCH;

/* 6. An ongoing ownership period cannot have an end year. */
BEGIN TRY
    INSERT INTO dbo.ownership_period(period_id, object_id, owner_id, end_from, is_ongoing)
    VALUES (99001, 99001, 99002, 1940, 1);
    PRINT 'FAIL: ongoing period with an end year was accepted';
END TRY
BEGIN CATCH
    PRINT CONCAT('PASS 6 - ongoing period check enforced: ', ERROR_MESSAGE());
END CATCH;

/* 7. Confidence values are restricted to the agreed scale. */
BEGIN TRY
    INSERT INTO dbo.ownership_period(period_id, object_id, owner_id, certainty)
    VALUES (99002, 99001, 99002, 'GUESS');
    PRINT 'FAIL: invalid confidence was accepted';
END TRY
BEGIN CATCH
    PRINT CONCAT('PASS 7 - confidence check enforced: ', ERROR_MESSAGE());
END CATCH;

/* 8. One acquisition event cannot start two ownership periods. */
BEGIN TRY
    INSERT INTO dbo.ownership_period(period_id, object_id, owner_id, start_from, start_event_id)
    VALUES (99003, 99001, 99002, 1932, 99003);
    INSERT INTO dbo.ownership_period(period_id, object_id, owner_id, start_from, start_event_id)
    VALUES (99004, 99001, 99003, 1932, 99003);
    PRINT 'FAIL: duplicated start event was accepted';
END TRY
BEGIN CATCH
    PRINT CONCAT('PASS 8 - unique start event enforced: ', ERROR_MESSAGE());
END CATCH;

ROLLBACK TRANSACTION;
PRINT 'Constraint test setup and test rows rolled back.';
