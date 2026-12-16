-- Member 4 TEST schema (postgresql): the tables Member 4's queries need, following the
-- team's logical model (member1/diagrams/logical_model.dbml) and Anthony's column names.
-- This is NOT Member 5's 01_schema.sql and NOT the team database. Exhibition, loan,
-- restoration-subtype and location tables are omitted because Q3/Q5/Q9/Q10 do not need them.
-- SOURCE and CLAIM are complete here (reliability, wording, page_ref, target constraint),
-- unlike reduced fixtures that cannot run Q9/Q10.

CREATE TABLE party (
  party_id INT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  party_type VARCHAR(12) NOT NULL
    CONSTRAINT chk_party_type CHECK (party_type IN ('PERSON','INSTITUTION','FAMILY'))
);

CREATE TABLE museum_object (
  object_id INT PRIMARY KEY,
  accession_no VARCHAR(20) UNIQUE,
  title VARCHAR(160) NOT NULL,
  parent_object_id INT,
  CONSTRAINT fk_object_parent FOREIGN KEY (parent_object_id)
    REFERENCES museum_object (object_id),
  CONSTRAINT chk_object_not_own_part
    CHECK (parent_object_id IS NULL OR parent_object_id <> object_id)
);

CREATE TABLE event (
  event_id INT PRIMARY KEY,
  object_id INT NOT NULL,
  event_type VARCHAR(12) NOT NULL
    CONSTRAINT chk_event_type CHECK (event_type IN ('ACQUISITION','LOAN','RESTORATION')),
  year_from INT,
  year_to INT,
  notes TEXT,
  CONSTRAINT chk_event_year_range
    CHECK (year_from IS NULL OR year_to IS NULL OR year_from <= year_to),
  CONSTRAINT uq_event_id_object UNIQUE (event_id, object_id),
  CONSTRAINT fk_event_object FOREIGN KEY (object_id)
    REFERENCES museum_object (object_id)
);

CREATE TABLE ownership_period (
  period_id INT PRIMARY KEY,
  object_id INT NOT NULL,
  owner_id INT NOT NULL,
  start_from INT,
  start_to INT,
  end_from INT,
  end_to INT,
  is_ongoing BOOLEAN NOT NULL DEFAULT FALSE,
  certainty VARCHAR(10),
  start_event_id INT UNIQUE,
  end_event_id INT UNIQUE,
  CONSTRAINT chk_period_start_range
    CHECK (start_from IS NULL OR start_to IS NULL OR start_from <= start_to),
  CONSTRAINT chk_period_end_range
    CHECK (end_from IS NULL OR end_to IS NULL OR end_from <= end_to),
  CONSTRAINT chk_period_order
    CHECK (start_from IS NULL OR end_to IS NULL OR start_from <= end_to),
  CONSTRAINT chk_period_core
    CHECK (start_to IS NULL OR end_from IS NULL OR start_to <= end_from),
  CONSTRAINT chk_period_ongoing
    CHECK (NOT is_ongoing OR (end_from IS NULL AND end_to IS NULL AND end_event_id IS NULL)),
  CONSTRAINT chk_period_certainty
    CHECK (certainty IS NULL OR certainty IN ('CERTAIN','PROBABLE','POSSIBLE','DOUBTFUL')),
  CONSTRAINT chk_period_events_differ
    CHECK (start_event_id IS NULL OR end_event_id IS NULL OR start_event_id <> end_event_id),
  CONSTRAINT fk_period_object FOREIGN KEY (object_id)
    REFERENCES museum_object (object_id),
  CONSTRAINT fk_period_owner FOREIGN KEY (owner_id)
    REFERENCES party (party_id),
  -- A period's start/end event must concern the same object (composite FK).
  CONSTRAINT fk_period_start_event FOREIGN KEY (start_event_id, object_id)
    REFERENCES event (event_id, object_id),
  CONSTRAINT fk_period_end_event FOREIGN KEY (end_event_id, object_id)
    REFERENCES event (event_id, object_id)
);

CREATE TABLE source (
  source_id INT PRIMARY KEY,
  title VARCHAR(200) NOT NULL,
  source_type VARCHAR(12)
    CONSTRAINT chk_source_type
    CHECK (source_type IS NULL OR source_type IN
      ('ARCHIVE','CATALOGUE','LETTER','INVENTORY','INTERVIEW','BOOK')),
  author VARCHAR(120),
  pub_year INT,
  reference VARCHAR(200),
  reliability VARCHAR(6)
    CONSTRAINT chk_source_reliability
    CHECK (reliability IS NULL OR reliability IN ('HIGH','MEDIUM','LOW'))
);

CREATE TABLE claim (
  claim_id INT PRIMARY KEY,
  source_id INT NOT NULL,
  object_id INT NOT NULL,
  claim_type VARCHAR(10) NOT NULL
    CONSTRAINT chk_claim_type CHECK (claim_type IN ('OWNERSHIP','EVENT')),
  owner_party_id INT,
  event_id INT,
  start_from INT,
  start_to INT,
  end_from INT,
  end_to INT,
  confidence VARCHAR(10) NOT NULL
    CONSTRAINT chk_claim_confidence
    CHECK (confidence IN ('CERTAIN','PROBABLE','POSSIBLE','DOUBTFUL')),
  wording TEXT,
  page_ref VARCHAR(40),
  -- Exactly one target: an OWNERSHIP claim names an owner and no event;
  -- an EVENT claim dates an event and names no owner. Both or neither is rejected.
  CONSTRAINT chk_claim_target CHECK (
    (claim_type = 'OWNERSHIP' AND owner_party_id IS NOT NULL AND event_id IS NULL)
    OR
    (claim_type = 'EVENT' AND event_id IS NOT NULL AND owner_party_id IS NULL)
  ),
  CONSTRAINT chk_claim_start_range
    CHECK (start_from IS NULL OR start_to IS NULL OR start_from <= start_to),
  CONSTRAINT chk_claim_end_range
    CHECK (end_from IS NULL OR end_to IS NULL OR end_from <= end_to),
  CONSTRAINT chk_claim_order
    CHECK (start_from IS NULL OR end_to IS NULL OR start_from <= end_to),
  CONSTRAINT chk_claim_core
    CHECK (start_to IS NULL OR end_from IS NULL OR start_to <= end_from),
  CONSTRAINT fk_claim_source FOREIGN KEY (source_id)
    REFERENCES source (source_id),
  CONSTRAINT fk_claim_object FOREIGN KEY (object_id)
    REFERENCES museum_object (object_id),
  CONSTRAINT fk_claim_owner FOREIGN KEY (owner_party_id)
    REFERENCES party (party_id),
  -- An EVENT claim must date an event of the same object it is about.
  CONSTRAINT fk_claim_event_same_object FOREIGN KEY (event_id, object_id)
    REFERENCES event (event_id, object_id)
);

CREATE TABLE period_evidence (
  period_id INT NOT NULL,
  claim_id INT NOT NULL,
  stance VARCHAR(12) NOT NULL
    CONSTRAINT chk_evidence_stance CHECK (stance IN ('SUPPORTS','CONTRADICTS')),
  CONSTRAINT pk_period_evidence PRIMARY KEY (period_id, claim_id),
  CONSTRAINT fk_evidence_period FOREIGN KEY (period_id)
    REFERENCES ownership_period (period_id),
  CONSTRAINT fk_evidence_claim FOREIGN KEY (claim_id)
    REFERENCES claim (claim_id)
);
