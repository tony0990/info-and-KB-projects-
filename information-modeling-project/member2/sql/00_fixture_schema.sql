-- Minimal tables needed to test Q2, Q2b and Q7. The team schema (01_schema.sql, Member 5) replaces this file.
-- Foreign keys are table-level on purpose: MySQL 8 / MariaDB silently ignore column-level REFERENCES.
-- SQL Server (T-SQL) version: converted from the SQLite original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

DROP TABLE IF EXISTS loan_exhibition;
DROP TABLE IF EXISTS loan;
DROP TABLE IF EXISTS exhibition;
DROP TABLE IF EXISTS [event];
DROP TABLE IF EXISTS museum_object;
DROP TABLE IF EXISTS institution;
DROP TABLE IF EXISTS party;
DROP TABLE IF EXISTS location;

CREATE TABLE location (
    location_id INTEGER PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    location_type VARCHAR(20) CHECK (location_type IN ('COUNTRY','CITY','SITE','BUILDING','ROOM')),
    parent_location_id INTEGER,
    FOREIGN KEY (parent_location_id) REFERENCES location(location_id)
);

CREATE TABLE party (
    party_id INTEGER PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    party_type VARCHAR(20) NOT NULL CHECK (party_type IN ('PERSON','INSTITUTION','FAMILY'))
);

CREATE TABLE institution (
    party_id INTEGER PRIMARY KEY,
    institution_type VARCHAR(30),
    location_id INTEGER,
    FOREIGN KEY (party_id) REFERENCES party(party_id),
    FOREIGN KEY (location_id) REFERENCES location(location_id)
);

CREATE TABLE museum_object (
    object_id INTEGER PRIMARY KEY,
    accession_no VARCHAR(60),
    title VARCHAR(160) NOT NULL,
    object_type VARCHAR(60),
    parent_object_id INTEGER,
    holder_id INTEGER,
    current_location_id INTEGER,
    CHECK (parent_object_id IS NULL OR parent_object_id <> object_id),
    FOREIGN KEY (parent_object_id) REFERENCES museum_object(object_id),
    FOREIGN KEY (holder_id) REFERENCES institution(party_id),
    FOREIGN KEY (current_location_id) REFERENCES location(location_id)
);
CREATE UNIQUE INDEX ux_museum_object_accession_no ON museum_object(accession_no) WHERE accession_no IS NOT NULL;

CREATE TABLE [event] (
    event_id INTEGER PRIMARY KEY,
    object_id INTEGER NOT NULL,
    event_type VARCHAR(20) NOT NULL CHECK (event_type IN ('ACQUISITION','LOAN','RESTORATION')),
    year_from INTEGER,
    year_to INTEGER,
    location_id INTEGER,
    notes NVARCHAR(MAX),
    UNIQUE (event_id, event_type),
    FOREIGN KEY (object_id) REFERENCES museum_object(object_id),
    FOREIGN KEY (location_id) REFERENCES location(location_id)
);

CREATE TABLE loan (
    event_id INTEGER PRIMARY KEY,
    event_type VARCHAR(20) NOT NULL DEFAULT 'LOAN' CHECK (event_type = 'LOAN'),
    lender_id INTEGER NOT NULL,
    borrower_id INTEGER NOT NULL,
    insurance_value DECIMAL(14,2),
    FOREIGN KEY (event_id, event_type) REFERENCES [event](event_id, event_type),
    FOREIGN KEY (lender_id) REFERENCES party(party_id),
    FOREIGN KEY (borrower_id) REFERENCES institution(party_id)
);

CREATE TABLE exhibition (
    exhibition_id INTEGER PRIMARY KEY,
    title VARCHAR(180) NOT NULL,
    start_date DATE,
    end_date DATE,
    venue_location_id INTEGER NOT NULL,
    organiser_id INTEGER,
    FOREIGN KEY (venue_location_id) REFERENCES location(location_id),
    FOREIGN KEY (organiser_id) REFERENCES institution(party_id)
);

CREATE TABLE loan_exhibition (
    loan_event_id INTEGER NOT NULL,
    exhibition_id INTEGER NOT NULL,
    PRIMARY KEY (loan_event_id, exhibition_id),
    FOREIGN KEY (loan_event_id) REFERENCES loan(event_id),
    FOREIGN KEY (exhibition_id) REFERENCES exhibition(exhibition_id)
);
