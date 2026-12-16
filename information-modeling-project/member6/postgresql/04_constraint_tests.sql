/*
  Member 5 constraint checks, PostgreSQL translation of
  member5/04_constraint_tests.sql (same 8 statements that must fail).
  Run after 01_schema.sql. Setup and test rows are rolled back.
*/
BEGIN;

INSERT INTO location(location_id, name, location_type)
VALUES (99001, 'Test location', 'CITY');

INSERT INTO party(party_id, name, party_type)
VALUES (99001, 'Test person', 'PERSON'),
       (99002, 'Test museum', 'INSTITUTION'),
       (99003, 'Test family', 'FAMILY');

INSERT INTO person(party_id, party_type, birth_year, death_year)
VALUES (99001, 'PERSON', 1900, 1970);

INSERT INTO institution(party_id, party_type, institution_type, location_id)
VALUES (99002, 'INSTITUTION', 'MUSEUM', 99001);

INSERT INTO museum_object(object_id, accession_no, title)
VALUES (99001, 'TEST-99001', 'Test object');

INSERT INTO event(event_id, object_id, event_type, year_from, year_to)
VALUES (99001, 99001, 'ACQUISITION', 1930, 1930),
       (99002, 99001, 'LOAN', 1931, 1931),
       (99003, 99001, 'ACQUISITION', 1932, 1932);

INSERT INTO acquisition(event_id, event_type, object_id, method, to_party_id)
VALUES (99001, 'ACQUISITION', 99001, 'PURCHASE', 99002),
       (99003, 'ACQUISITION', 99001, 'GIFT', 99002);

/* 1. A PERSON subtype row cannot point at an INSTITUTION party. */
DO $$ BEGIN
    INSERT INTO person(party_id, party_type) VALUES (99002, 'PERSON');
    RAISE NOTICE 'FAIL: party subtype mismatch was accepted';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'PASS 1 - subtype type enforced: %', SQLERRM;
END $$;

/* 2. An event date range cannot run backwards. */
DO $$ BEGIN
    INSERT INTO event(event_id, object_id, event_type, year_from, year_to)
    VALUES (99004, 99001, 'RESTORATION', 1937, 1935);
    RAISE NOTICE 'FAIL: reversed event years were accepted';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'PASS 2 - event year range enforced: %', SQLERRM;
END $$;

/* 3. An ACQUISITION subtype cannot point at a LOAN supertype event. */
DO $$ BEGIN
    INSERT INTO acquisition(event_id, event_type, object_id, method, to_party_id)
    VALUES (99002, 'ACQUISITION', 99001, 'PURCHASE', 99002);
    RAISE NOTICE 'FAIL: mismatched event subtype was accepted';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'PASS 3 - event subtype FK enforced: %', SQLERRM;
END $$;

/* 4. An object cannot be its own parent fragment. */
DO $$ BEGIN
    UPDATE museum_object SET parent_object_id = object_id
    WHERE object_id = 99001;
    RAISE NOTICE 'FAIL: self-parent object was accepted';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'PASS 4 - recursive self-parent check enforced: %', SQLERRM;
END $$;

/* 5. An ownership claim must name an owner and must not target an event. */
DO $$ BEGIN
    INSERT INTO source(source_id, title) VALUES (99001, 'Test source');
    INSERT INTO claim(claim_id, source_id, object_id, claim_type, confidence, event_id)
    VALUES (99001, 99001, 99001, 'OWNERSHIP', 'PROBABLE', 99001);
    RAISE NOTICE 'FAIL: invalid claim target was accepted';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'PASS 5 - claim target check enforced: %', SQLERRM;
END $$;

/* 6. An ongoing ownership period cannot have an end year. */
DO $$ BEGIN
    INSERT INTO ownership_period(period_id, object_id, owner_id, end_from, is_ongoing)
    VALUES (99001, 99001, 99002, 1940, TRUE);
    RAISE NOTICE 'FAIL: ongoing period with an end year was accepted';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'PASS 6 - ongoing period check enforced: %', SQLERRM;
END $$;

/* 7. Confidence values are restricted to the agreed scale. */
DO $$ BEGIN
    INSERT INTO ownership_period(period_id, object_id, owner_id, certainty)
    VALUES (99002, 99001, 99002, 'GUESS');
    RAISE NOTICE 'FAIL: invalid confidence was accepted';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'PASS 7 - confidence check enforced: %', SQLERRM;
END $$;

/* 8. One acquisition event cannot start two ownership periods. */
DO $$ BEGIN
    INSERT INTO ownership_period(period_id, object_id, owner_id, start_from, start_event_id)
    VALUES (99003, 99001, 99002, 1932, 99003);
    INSERT INTO ownership_period(period_id, object_id, owner_id, start_from, start_event_id)
    VALUES (99004, 99001, 99003, 1932, 99003);
    RAISE NOTICE 'FAIL: duplicated start event was accepted';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'PASS 8 - unique start event enforced: %', SQLERRM;
END $$;

ROLLBACK;
SELECT 'Constraint test setup and test rows rolled back.' AS note;
