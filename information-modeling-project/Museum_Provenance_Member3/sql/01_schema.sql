-- Member 3 TEST schema: the tables of member1/diagrams/logical_model.dbml that Member 3 and Q2/Q3 need.
-- This is NOT Member 5's 01_schema.sql. Exhibition tables are omitted. Runs on SQL Server 2016 or later.
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

CREATE TABLE location (location_id INT PRIMARY KEY, name VARCHAR(120) NOT NULL, location_type VARCHAR(10),
  parent_location_id INT, FOREIGN KEY (parent_location_id) REFERENCES location(location_id));

-- PARTY supertype. PERSON and INSTITUTION are disjoint (fixed party_type + composite FK).
CREATE TABLE party (party_id INT PRIMARY KEY, name VARCHAR(120) NOT NULL,
  party_type VARCHAR(12) NOT NULL CHECK (party_type IN ('PERSON','INSTITUTION','FAMILY')),
  UNIQUE (party_id, party_type));
CREATE TABLE person (party_id INT PRIMARY KEY,
  party_type VARCHAR(12) NOT NULL DEFAULT 'PERSON' CHECK (party_type = 'PERSON'),
  birth_year INT, death_year INT, CHECK (birth_year <= death_year),
  FOREIGN KEY (party_id, party_type) REFERENCES party(party_id, party_type));
CREATE TABLE institution (party_id INT PRIMARY KEY,
  party_type VARCHAR(12) NOT NULL DEFAULT 'INSTITUTION' CHECK (party_type = 'INSTITUTION'),
  institution_type VARCHAR(20), location_id INT,
  FOREIGN KEY (party_id, party_type) REFERENCES party(party_id, party_type),
  FOREIGN KEY (location_id) REFERENCES location(location_id));
-- CONSERVATOR is a role: it may overlap PERSON or INSTITUTION (a person or a studio).
CREATE TABLE conservator (party_id INT PRIMARY KEY, specialty VARCHAR(60),
  FOREIGN KEY (party_id) REFERENCES party(party_id));

-- A part is a museum_object with a parent; each part has its own holder.
CREATE TABLE museum_object (object_id INT PRIMARY KEY, accession_no VARCHAR(20),
  title VARCHAR(120) NOT NULL, parent_object_id INT, holder_id INT, current_location_id INT,
  FOREIGN KEY (parent_object_id) REFERENCES museum_object(object_id),
  FOREIGN KEY (holder_id) REFERENCES institution(party_id),
  FOREIGN KEY (current_location_id) REFERENCES location(location_id));
CREATE UNIQUE INDEX ux_museum_object_accession_no ON museum_object(accession_no) WHERE accession_no IS NOT NULL;

CREATE TABLE [event] (event_id INT PRIMARY KEY, object_id INT NOT NULL,
  event_type VARCHAR(12) NOT NULL CHECK (event_type IN ('ACQUISITION','LOAN','RESTORATION')),
  year_from INT, year_to INT, location_id INT, notes NVARCHAR(MAX),
  CHECK (year_from <= year_to), UNIQUE (event_id, event_type), UNIQUE (event_id, object_id),
  FOREIGN KEY (object_id) REFERENCES museum_object(object_id),
  FOREIGN KEY (location_id) REFERENCES location(location_id));
CREATE TABLE acquisition (event_id INT PRIMARY KEY,
  event_type VARCHAR(12) NOT NULL DEFAULT 'ACQUISITION' CHECK (event_type = 'ACQUISITION'),
  method VARCHAR(20) NOT NULL CHECK (method IN ('PURCHASE','GIFT','CONFISCATION','RESTITUTION','INHERITANCE')),
  to_party_id INT NOT NULL, from_party_id INT, price_amount DECIMAL(14,2), currency VARCHAR(3),
  FOREIGN KEY (event_id, event_type) REFERENCES [event](event_id, event_type),
  FOREIGN KEY (to_party_id) REFERENCES party(party_id),
  FOREIGN KEY (from_party_id) REFERENCES party(party_id));
CREATE TABLE loan (event_id INT PRIMARY KEY,
  event_type VARCHAR(12) NOT NULL DEFAULT 'LOAN' CHECK (event_type = 'LOAN'),
  lender_id INT NOT NULL, borrower_id INT NOT NULL, insurance_value DECIMAL(14,2),
  FOREIGN KEY (event_id, event_type) REFERENCES [event](event_id, event_type),
  FOREIGN KEY (lender_id) REFERENCES party(party_id),
  FOREIGN KEY (borrower_id) REFERENCES institution(party_id));
CREATE TABLE restoration (event_id INT PRIMARY KEY,
  event_type VARCHAR(12) NOT NULL DEFAULT 'RESTORATION' CHECK (event_type = 'RESTORATION'),
  treatment NVARCHAR(MAX), condition_before VARCHAR(60), condition_after VARCHAR(60),
  FOREIGN KEY (event_id, event_type) REFERENCES [event](event_id, event_type));
CREATE TABLE restoration_conservator (event_id INT, conservator_id INT, role VARCHAR(40),
  PRIMARY KEY (event_id, conservator_id),
  FOREIGN KEY (event_id) REFERENCES restoration(event_id),
  FOREIGN KEY (conservator_id) REFERENCES conservator(party_id));

CREATE TABLE ownership_period (period_id INT PRIMARY KEY, object_id INT NOT NULL, owner_id INT NOT NULL,
  start_from INT, start_to INT, end_from INT, end_to INT,
  is_ongoing BIT NOT NULL DEFAULT 0, certainty VARCHAR(10),
  start_event_id INT, end_event_id INT,
  CHECK (start_from <= start_to), CHECK (end_from <= end_to), CHECK (start_from <= end_to),
  CHECK (is_ongoing = 0 OR (end_from IS NULL AND end_to IS NULL)),
  CHECK (is_ongoing = 0 OR end_event_id IS NULL),
  CHECK (start_event_id <> end_event_id),
  CHECK (certainty IN ('CERTAIN','PROBABLE','POSSIBLE','DOUBTFUL')),
  FOREIGN KEY (object_id) REFERENCES museum_object(object_id),
  FOREIGN KEY (owner_id) REFERENCES party(party_id),
  -- only ACQUISITION events may start or end a period, and only for the same object
  FOREIGN KEY (start_event_id) REFERENCES acquisition(event_id),
  FOREIGN KEY (end_event_id) REFERENCES acquisition(event_id),
  FOREIGN KEY (start_event_id, object_id) REFERENCES [event](event_id, object_id),
  FOREIGN KEY (end_event_id, object_id) REFERENCES [event](event_id, object_id));
CREATE UNIQUE INDEX ux_ownership_period_start_event_id ON ownership_period(start_event_id) WHERE start_event_id IS NOT NULL;
CREATE UNIQUE INDEX ux_ownership_period_end_event_id ON ownership_period(end_event_id) WHERE end_event_id IS NOT NULL;

CREATE TABLE [source] (source_id INT PRIMARY KEY, title VARCHAR(120) NOT NULL);
CREATE TABLE claim (claim_id INT PRIMARY KEY, source_id INT NOT NULL, object_id INT NOT NULL,
  claim_type VARCHAR(10) NOT NULL CHECK (claim_type IN ('OWNERSHIP','EVENT')),
  owner_party_id INT, event_id INT, start_from INT, start_to INT, end_from INT, end_to INT,
  confidence VARCHAR(10) NOT NULL CHECK (confidence IN ('CERTAIN','PROBABLE','POSSIBLE','DOUBTFUL')),
  FOREIGN KEY (source_id) REFERENCES [source](source_id),
  FOREIGN KEY (object_id) REFERENCES museum_object(object_id),
  FOREIGN KEY (owner_party_id) REFERENCES party(party_id),
  FOREIGN KEY (event_id) REFERENCES [event](event_id));
CREATE TABLE period_evidence (period_id INT, claim_id INT,
  stance VARCHAR(12) NOT NULL CHECK (stance IN ('SUPPORTS','CONTRADICTS')),
  PRIMARY KEY (period_id, claim_id),
  FOREIGN KEY (period_id) REFERENCES ownership_period(period_id),
  FOREIGN KEY (claim_id) REFERENCES claim(claim_id));
