/*
  Museum Provenance - Member 5 logical schema, PostgreSQL translation
  Faithful translation of member5/01_schema.sql (SQL Server T-SQL):
  same 17 tables, same columns, same keys and CHECK/FK constraints.
  Differences forced by the dialect only:
    - dbo. prefix dropped; [event]/[source] unquoted (not reserved here)
    - NVARCHAR(n) -> VARCHAR(n), NVARCHAR(MAX) -> TEXT, BIT -> BOOLEAN
    - filtered unique indexes -> partial unique indexes (WHERE ...)
  Run this in a dedicated project database. Re-runnable: drops first.
*/

DROP TABLE IF EXISTS restoration_conservator;
DROP TABLE IF EXISTS loan_exhibition;
DROP TABLE IF EXISTS period_evidence;
DROP TABLE IF EXISTS ownership_period;
DROP TABLE IF EXISTS claim;
DROP TABLE IF EXISTS exhibition;
DROP TABLE IF EXISTS restoration;
DROP TABLE IF EXISTS loan;
DROP TABLE IF EXISTS acquisition;
DROP TABLE IF EXISTS event;
DROP TABLE IF EXISTS source;
DROP TABLE IF EXISTS museum_object;
DROP TABLE IF EXISTS conservator;
DROP TABLE IF EXISTS institution;
DROP TABLE IF EXISTS person;
DROP TABLE IF EXISTS party;
DROP TABLE IF EXISTS location;

CREATE TABLE location (
    location_id        INT          NOT NULL,
    name               VARCHAR(120) NOT NULL,
    location_type      VARCHAR(10)  NOT NULL,
    parent_location_id INT          NULL,
    CONSTRAINT pk_location PRIMARY KEY (location_id),
    CONSTRAINT ck_location_type CHECK (location_type IN ('COUNTRY','CITY','SITE','BUILDING','ROOM')),
    CONSTRAINT ck_location_not_own_parent CHECK (parent_location_id IS NULL OR parent_location_id <> location_id),
    CONSTRAINT fk_location_parent FOREIGN KEY (parent_location_id) REFERENCES location(location_id)
);

CREATE TABLE party (
    party_id   INT          NOT NULL,
    name       VARCHAR(160) NOT NULL,
    party_type VARCHAR(12)  NOT NULL,
    CONSTRAINT pk_party PRIMARY KEY (party_id),
    CONSTRAINT uq_party_id_type UNIQUE (party_id, party_type),
    CONSTRAINT ck_party_type CHECK (party_type IN ('PERSON','INSTITUTION','FAMILY'))
);

CREATE TABLE person (
    party_id   INT         NOT NULL,
    party_type VARCHAR(12) NOT NULL DEFAULT 'PERSON',
    birth_year INT         NULL,
    death_year INT         NULL,
    CONSTRAINT pk_person PRIMARY KEY (party_id),
    CONSTRAINT ck_person_type CHECK (party_type = 'PERSON'),
    CONSTRAINT ck_person_life_dates CHECK (birth_year IS NULL OR death_year IS NULL OR birth_year <= death_year),
    CONSTRAINT fk_person_party FOREIGN KEY (party_id, party_type) REFERENCES party(party_id, party_type)
);

CREATE TABLE institution (
    party_id         INT         NOT NULL,
    party_type       VARCHAR(12) NOT NULL DEFAULT 'INSTITUTION',
    institution_type VARCHAR(24) NULL,
    location_id      INT         NULL,
    CONSTRAINT pk_institution PRIMARY KEY (party_id),
    CONSTRAINT ck_institution_party_type CHECK (party_type = 'INSTITUTION'),
    CONSTRAINT ck_institution_type CHECK (institution_type IS NULL OR institution_type IN ('MUSEUM','DEALER','AUCTION_HOUSE','STATE','LIBRARY','STUDIO','OTHER')),
    CONSTRAINT fk_institution_party FOREIGN KEY (party_id, party_type) REFERENCES party(party_id, party_type),
    CONSTRAINT fk_institution_location FOREIGN KEY (location_id) REFERENCES location(location_id)
);

/* CONSERVATOR is a role and may overlap PERSON or INSTITUTION. */
CREATE TABLE conservator (
    party_id  INT         NOT NULL,
    specialty VARCHAR(80) NULL,
    CONSTRAINT pk_conservator PRIMARY KEY (party_id),
    CONSTRAINT fk_conservator_party FOREIGN KEY (party_id) REFERENCES party(party_id)
);

CREATE TABLE museum_object (
    object_id           INT          NOT NULL,
    accession_no        VARCHAR(60)  NULL,
    title               VARCHAR(160) NOT NULL,
    object_type         VARCHAR(80)  NULL,
    parent_object_id    INT          NULL,
    holder_id           INT          NULL,
    current_location_id INT          NULL,
    CONSTRAINT pk_museum_object PRIMARY KEY (object_id),
    CONSTRAINT ck_object_not_own_part CHECK (parent_object_id IS NULL OR parent_object_id <> object_id),
    CONSTRAINT fk_object_parent FOREIGN KEY (parent_object_id) REFERENCES museum_object(object_id),
    CONSTRAINT fk_object_holder FOREIGN KEY (holder_id) REFERENCES institution(party_id),
    CONSTRAINT fk_object_location FOREIGN KEY (current_location_id) REFERENCES location(location_id)
);

/* Fragments may have no accession number; enforce uniqueness only when one exists. */
CREATE UNIQUE INDEX ux_museum_object_accession ON museum_object(accession_no) WHERE accession_no IS NOT NULL;

CREATE TABLE source (
    source_id   INT          NOT NULL,
    title       VARCHAR(200) NOT NULL,
    source_type VARCHAR(12)  NULL,
    author      VARCHAR(120) NULL,
    pub_year    INT          NULL,
    reference   VARCHAR(200) NULL,
    reliability VARCHAR(6)   NULL,
    CONSTRAINT pk_source PRIMARY KEY (source_id),
    CONSTRAINT ck_source_type CHECK (source_type IS NULL OR source_type IN ('ARCHIVE','CATALOGUE','LETTER','INVENTORY','INTERVIEW','BOOK')),
    CONSTRAINT ck_source_reliability CHECK (reliability IS NULL OR reliability IN ('HIGH','MEDIUM','LOW'))
);

CREATE TABLE event (
    event_id    INT          NOT NULL,
    object_id   INT          NOT NULL,
    event_type  VARCHAR(12)  NOT NULL,
    year_from   INT          NULL,
    year_to     INT          NULL,
    location_id INT          NULL,
    notes       TEXT         NULL,
    CONSTRAINT pk_event PRIMARY KEY (event_id),
    CONSTRAINT uq_event_id_type UNIQUE (event_id, event_type),
    CONSTRAINT uq_event_id_object UNIQUE (event_id, object_id),
    CONSTRAINT ck_event_type CHECK (event_type IN ('ACQUISITION','LOAN','RESTORATION')),
    CONSTRAINT ck_event_year_range CHECK (year_from IS NULL OR year_to IS NULL OR year_from <= year_to),
    CONSTRAINT fk_event_object FOREIGN KEY (object_id) REFERENCES museum_object(object_id),
    CONSTRAINT fk_event_location FOREIGN KEY (location_id) REFERENCES location(location_id)
);

CREATE TABLE acquisition (
    event_id      INT           NOT NULL,
    event_type    VARCHAR(12)   NOT NULL DEFAULT 'ACQUISITION',
    object_id     INT           NOT NULL,
    method        VARCHAR(14)   NOT NULL,
    to_party_id   INT           NOT NULL,
    from_party_id INT           NULL,
    price_amount  DECIMAL(14,2) NULL,
    currency      CHAR(3)       NULL,
    CONSTRAINT pk_acquisition PRIMARY KEY (event_id),
    CONSTRAINT uq_acquisition_event_object UNIQUE (event_id, object_id),
    CONSTRAINT ck_acquisition_event_type CHECK (event_type = 'ACQUISITION'),
    CONSTRAINT ck_acquisition_method CHECK (method IN ('PURCHASE','GIFT','CONFISCATION','RESTITUTION','INHERITANCE')),
    CONSTRAINT ck_acquisition_price CHECK (price_amount IS NULL OR price_amount >= 0),
    CONSTRAINT fk_acquisition_event_type FOREIGN KEY (event_id, event_type) REFERENCES event(event_id, event_type),
    CONSTRAINT fk_acquisition_event_object FOREIGN KEY (event_id, object_id) REFERENCES event(event_id, object_id),
    CONSTRAINT fk_acquisition_to_party FOREIGN KEY (to_party_id) REFERENCES party(party_id),
    CONSTRAINT fk_acquisition_from_party FOREIGN KEY (from_party_id) REFERENCES party(party_id)
);

CREATE TABLE loan (
    event_id        INT           NOT NULL,
    event_type      VARCHAR(12)   NOT NULL DEFAULT 'LOAN',
    lender_id       INT           NOT NULL,
    borrower_id     INT           NOT NULL,
    insurance_value DECIMAL(14,2) NULL,
    CONSTRAINT pk_loan PRIMARY KEY (event_id),
    CONSTRAINT ck_loan_event_type CHECK (event_type = 'LOAN'),
    CONSTRAINT ck_loan_insurance_value CHECK (insurance_value IS NULL OR insurance_value >= 0),
    CONSTRAINT fk_loan_event_type FOREIGN KEY (event_id, event_type) REFERENCES event(event_id, event_type),
    CONSTRAINT fk_loan_lender FOREIGN KEY (lender_id) REFERENCES party(party_id),
    CONSTRAINT fk_loan_borrower FOREIGN KEY (borrower_id) REFERENCES institution(party_id)
);

CREATE TABLE restoration (
    event_id         INT         NOT NULL,
    event_type       VARCHAR(12) NOT NULL DEFAULT 'RESTORATION',
    treatment        TEXT        NULL,
    condition_before VARCHAR(80) NULL,
    condition_after  VARCHAR(80) NULL,
    CONSTRAINT pk_restoration PRIMARY KEY (event_id),
    CONSTRAINT ck_restoration_event_type CHECK (event_type = 'RESTORATION'),
    CONSTRAINT fk_restoration_event_type FOREIGN KEY (event_id, event_type) REFERENCES event(event_id, event_type)
);

CREATE TABLE exhibition (
    exhibition_id     INT          NOT NULL,
    title             VARCHAR(180) NOT NULL,
    start_date        DATE         NULL,
    end_date          DATE         NULL,
    venue_location_id INT          NOT NULL,
    organiser_id      INT          NULL,
    CONSTRAINT pk_exhibition PRIMARY KEY (exhibition_id),
    CONSTRAINT ck_exhibition_dates CHECK (start_date IS NULL OR end_date IS NULL OR start_date <= end_date),
    CONSTRAINT fk_exhibition_venue FOREIGN KEY (venue_location_id) REFERENCES location(location_id),
    CONSTRAINT fk_exhibition_organiser FOREIGN KEY (organiser_id) REFERENCES institution(party_id)
);

CREATE TABLE claim (
    claim_id       INT         NOT NULL,
    source_id      INT         NOT NULL,
    object_id      INT         NOT NULL,
    claim_type     VARCHAR(10) NOT NULL,
    owner_party_id INT         NULL,
    event_id       INT         NULL,
    start_from     INT         NULL,
    start_to       INT         NULL,
    end_from       INT         NULL,
    end_to         INT         NULL,
    confidence     VARCHAR(10) NOT NULL,
    wording        TEXT        NULL,
    page_ref       VARCHAR(40) NULL,
    CONSTRAINT pk_claim PRIMARY KEY (claim_id),
    CONSTRAINT ck_claim_type CHECK (claim_type IN ('OWNERSHIP','EVENT')),
    CONSTRAINT ck_claim_confidence CHECK (confidence IN ('CERTAIN','PROBABLE','POSSIBLE','DOUBTFUL')),
    CONSTRAINT ck_claim_target CHECK (
        (claim_type = 'OWNERSHIP' AND owner_party_id IS NOT NULL AND event_id IS NULL)
        OR (claim_type = 'EVENT' AND event_id IS NOT NULL AND owner_party_id IS NULL)
    ),
    CONSTRAINT ck_claim_start_range CHECK (start_from IS NULL OR start_to IS NULL OR start_from <= start_to),
    CONSTRAINT ck_claim_end_range CHECK (end_from IS NULL OR end_to IS NULL OR end_from <= end_to),
    CONSTRAINT ck_claim_order CHECK (start_from IS NULL OR end_to IS NULL OR start_from <= end_to),
    CONSTRAINT ck_claim_core CHECK (start_to IS NULL OR end_from IS NULL OR start_to <= end_from),
    CONSTRAINT fk_claim_source FOREIGN KEY (source_id) REFERENCES source(source_id),
    CONSTRAINT fk_claim_object FOREIGN KEY (object_id) REFERENCES museum_object(object_id),
    CONSTRAINT fk_claim_owner FOREIGN KEY (owner_party_id) REFERENCES party(party_id),
    CONSTRAINT fk_claim_event_same_object FOREIGN KEY (event_id, object_id) REFERENCES event(event_id, object_id)
);

CREATE TABLE ownership_period (
    period_id      INT         NOT NULL,
    object_id      INT         NOT NULL,
    owner_id       INT         NOT NULL,
    start_from     INT         NULL,
    start_to       INT         NULL,
    end_from       INT         NULL,
    end_to         INT         NULL,
    is_ongoing     BOOLEAN     NOT NULL DEFAULT FALSE,
    certainty      VARCHAR(10) NULL,
    start_event_id INT         NULL,
    end_event_id   INT         NULL,
    CONSTRAINT pk_ownership_period PRIMARY KEY (period_id),
    CONSTRAINT ck_period_start_range CHECK (start_from IS NULL OR start_to IS NULL OR start_from <= start_to),
    CONSTRAINT ck_period_end_range CHECK (end_from IS NULL OR end_to IS NULL OR end_from <= end_to),
    CONSTRAINT ck_period_order CHECK (start_from IS NULL OR end_to IS NULL OR start_from <= end_to),
    CONSTRAINT ck_period_core CHECK (start_to IS NULL OR end_from IS NULL OR start_to <= end_from),
    CONSTRAINT ck_period_ongoing CHECK (is_ongoing = FALSE OR (end_from IS NULL AND end_to IS NULL AND end_event_id IS NULL)),
    CONSTRAINT ck_period_certainty CHECK (certainty IS NULL OR certainty IN ('CERTAIN','PROBABLE','POSSIBLE','DOUBTFUL')),
    CONSTRAINT ck_period_events_differ CHECK (start_event_id IS NULL OR end_event_id IS NULL OR start_event_id <> end_event_id),
    CONSTRAINT fk_period_object FOREIGN KEY (object_id) REFERENCES museum_object(object_id),
    CONSTRAINT fk_period_owner FOREIGN KEY (owner_id) REFERENCES party(party_id),
    CONSTRAINT fk_period_start_acquisition FOREIGN KEY (start_event_id, object_id) REFERENCES acquisition(event_id, object_id),
    CONSTRAINT fk_period_end_acquisition FOREIGN KEY (end_event_id, object_id) REFERENCES acquisition(event_id, object_id)
);

/* Partial unique indexes allow many periods to have an unknown start/end event. */
CREATE UNIQUE INDEX ux_period_start_event ON ownership_period(start_event_id) WHERE start_event_id IS NOT NULL;
CREATE UNIQUE INDEX ux_period_end_event ON ownership_period(end_event_id) WHERE end_event_id IS NOT NULL;

CREATE TABLE period_evidence (
    period_id INT         NOT NULL,
    claim_id  INT         NOT NULL,
    stance    VARCHAR(12) NOT NULL,
    CONSTRAINT pk_period_evidence PRIMARY KEY (period_id, claim_id),
    CONSTRAINT ck_evidence_stance CHECK (stance IN ('SUPPORTS','CONTRADICTS')),
    CONSTRAINT fk_evidence_period FOREIGN KEY (period_id) REFERENCES ownership_period(period_id),
    CONSTRAINT fk_evidence_claim FOREIGN KEY (claim_id) REFERENCES claim(claim_id)
);

CREATE TABLE loan_exhibition (
    loan_event_id INT NOT NULL,
    exhibition_id INT NOT NULL,
    CONSTRAINT pk_loan_exhibition PRIMARY KEY (loan_event_id, exhibition_id),
    CONSTRAINT fk_loan_exhibition_loan FOREIGN KEY (loan_event_id) REFERENCES loan(event_id),
    CONSTRAINT fk_loan_exhibition_exhibition FOREIGN KEY (exhibition_id) REFERENCES exhibition(exhibition_id)
);

CREATE TABLE restoration_conservator (
    event_id       INT         NOT NULL,
    conservator_id INT         NOT NULL,
    role           VARCHAR(40) NULL,
    CONSTRAINT pk_restoration_conservator PRIMARY KEY (event_id, conservator_id),
    CONSTRAINT fk_restoration_conservator_event FOREIGN KEY (event_id) REFERENCES restoration(event_id),
    CONSTRAINT fk_restoration_conservator_party FOREIGN KEY (conservator_id) REFERENCES conservator(party_id)
);

/* Expected table count: 17 */
