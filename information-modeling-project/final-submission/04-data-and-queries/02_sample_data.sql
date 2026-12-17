/*
  Museum Provenance - Member 6 integrated sample data (02_sample_data.sql)
  Dialect: SQL Server T-SQL. Same rows in both demo folders; only literal syntax
  differs (is_ongoing 1/0 vs TRUE/FALSE, dbo. prefix in T-SQL).

  One coherent dataset: the Bronze-vase story shared by Members 3 and 4,
  merged with Member 2's awkward cases (fragments held by different
  institutions, a fragment of a fragment with unknown holder, a touring
  loan, a never-loaned object). Member 2's rows are merged in with new
  IDs (Statue 30-34 at three institutions, Member 2 vase 35-38 as a
  one-place negative case, Mask research loan event 56 with no
  exhibition). Negative cases that must NOT appear: Q1 gold pendant
  (overlapping periods), Q2 silver bowl and Member 2 vase (parts in
  one place), Q3 ceramic plate (same-year handover 1936).
  Run after 01_schema.sql. Re-running needs a fresh schema (01 drops and
  recreates the tables), because these INSERTs use fixed IDs.
*/

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SET NOCOUNT ON;
BEGIN TRANSACTION;

-- location: 24 rows
INSERT INTO dbo.location (location_id, name, location_type, parent_location_id) VALUES
    (1, 'Egypt', 'COUNTRY', NULL),
    (2, 'Cairo', 'CITY', 1),
    (3, 'City Museum site', 'SITE', 2),
    (4, 'Main building', 'BUILDING', 3),
    (5, 'Gallery 4', 'ROOM', 4),
    (22, 'Gallery 7', 'ROOM', 4),
    (19, 'Alexandria', 'CITY', 1),
    (20, 'Luxor', 'CITY', 1),
    (6, 'Germany', 'COUNTRY', NULL),
    (7, 'Berlin', 'CITY', 6),
    (21, 'Neues Museum site', 'SITE', 7),
    (8, 'Austria', 'COUNTRY', NULL),
    (9, 'Vienna', 'CITY', 8),
    (10, 'United Kingdom', 'COUNTRY', NULL),
    (11, 'London', 'CITY', 10),
    (12, 'British Museum site', 'SITE', 11),
    (13, 'France', 'COUNTRY', NULL),
    (14, 'Paris', 'CITY', 13),
    (15, 'Louvre site', 'SITE', 14),
    (16, 'USA', 'COUNTRY', NULL),
    (17, 'New York', 'CITY', 16),
    (18, 'Metropolitan Museum site', 'SITE', 17),
    (24, 'Harbour museum site', 'SITE', 19),
    (25, 'University museum site', 'SITE', 2);

-- party: 22 rows
INSERT INTO dbo.party (party_id, name, party_type) VALUES
    (1, 'Weber family', 'FAMILY'),
    (2, 'Ludwig Kaufmann', 'PERSON'),
    (3, 'Hans Becker', 'PERSON'),
    (4, 'German Reich', 'INSTITUTION'),
    (5, 'Galerie Hartmann', 'INSTITUTION'),
    (6, 'City Museum', 'INSTITUTION'),
    (7, 'Anna Weber', 'PERSON'),
    (8, 'Conservator A', 'PERSON'),
    (9, 'Studio B', 'INSTITUTION'),
    (10, 'British Museum', 'INSTITUTION'),
    (11, 'Louvre Museum', 'INSTITUTION'),
    (12, 'Metropolitan Museum', 'INSTITUTION'),
    (13, 'Example Family', 'FAMILY'),
    (14, 'Conservator C', 'PERSON'),
    (15, 'Studio D', 'INSTITUTION'),
    (16, 'University Museum', 'INSTITUTION'),
    (17, 'Lepke Auction House', 'INSTITUTION'),
    (18, 'Weber heirs', 'FAMILY'),
    (19, 'H. Weber', 'PERSON'),
    (21, 'Institution A', 'INSTITUTION'),
    (22, 'Institution B', 'INSTITUTION'),
    (23, 'Institution C', 'INSTITUTION');

-- person: 6 rows
INSERT INTO dbo.person (party_id, party_type, birth_year, death_year) VALUES
    (2, 'PERSON', 1885, 1951),
    (3, 'PERSON', 1890, 1944),
    (7, 'PERSON', 1912, 1998),
    (8, 'PERSON', 1930, 2010),
    (14, 'PERSON', 1945, NULL),
    (19, 'PERSON', 1870, 1925);

-- institution: 13 rows
INSERT INTO dbo.institution (party_id, party_type, institution_type, location_id) VALUES
    (4, 'INSTITUTION', 'STATE', 7),
    (5, 'INSTITUTION', 'DEALER', 7),
    (6, 'INSTITUTION', 'MUSEUM', 3),
    (9, 'INSTITUTION', 'STUDIO', 2),
    (10, 'INSTITUTION', 'MUSEUM', 12),
    (11, 'INSTITUTION', 'MUSEUM', 15),
    (12, 'INSTITUTION', 'MUSEUM', 18),
    (15, 'INSTITUTION', 'STUDIO', 19),
    (16, 'INSTITUTION', 'MUSEUM', 25),
    (17, 'INSTITUTION', 'AUCTION_HOUSE', 7),
    (21, 'INSTITUTION', 'MUSEUM', 3),
    (22, 'INSTITUTION', 'MUSEUM', 24),
    (23, 'INSTITUTION', 'MUSEUM', 25);

-- conservator: 4 rows
INSERT INTO dbo.conservator (party_id, specialty) VALUES
    (8, 'metals'),
    (9, 'metals'),
    (14, 'ceramics'),
    (15, 'wood and textiles');

-- museum_object: 33 rows
INSERT INTO dbo.museum_object (object_id, accession_no, title, object_type, parent_object_id, holder_id, current_location_id) VALUES
    (1, 'CMC-1001', 'Bronze vase', 'VESSEL', NULL, 6, 5),
    (2, 'CMC-1002', 'Carved ivory panel', 'IVORY', NULL, 6, 5),
    (3, 'CMC-1003', 'Marble head', 'SCULPTURE', NULL, 6, 22),
    (4, 'CMC-1004', 'Painted wooden chest', 'FURNITURE', NULL, 6, 22),
    (5, 'CMC-1005', 'Silver bowl', 'SILVERWARE', NULL, 6, 5),
    (6, 'CMC-1006', 'Bronze helmet', 'ARMOUR', NULL, 6, 22),
    (7, 'CMC-1007', 'Ceramic plate', 'CERAMIC', NULL, 6, 5),
    (8, 'CMC-1008', 'Gold pendant', 'JEWELLERY', NULL, 6, 5),
    (9, 'CMC-1009', 'Ink drawing of a harbour', 'WORK_ON_PAPER', NULL, NULL, NULL),
    (10, 'CMC-1001-F1', 'Vase handle', 'FRAGMENT', 1, 6, 5),
    (11, 'CMC-1001-F2', 'Vase lid', 'FRAGMENT', 1, 10, 12),
    (12, 'CMC-1001-F3', 'Vase base', 'FRAGMENT', 1, 11, 15),
    (13, NULL, 'Base sherd, holder unknown', 'FRAGMENT', 12, NULL, NULL),
    (14, 'CMC-1001-F4', 'Vase rim', 'FRAGMENT', 1, 10, 12),
    (15, 'CMC-1004-F1', 'Chest lid', 'FRAGMENT', 4, 6, 22),
    (16, 'CMC-1004-F2', 'Chest panel', 'FRAGMENT', 4, 12, 18),
    (17, 'CMC-1005-F1', 'Bowl foot', 'FRAGMENT', 5, 6, 5),
    (18, 'CMC-1005-F2', 'Bowl handle', 'FRAGMENT', 5, 6, 5),
    (19, 'CMC-1010', 'Mask', 'MASK', NULL, 16, 2),
    (20, 'CMC-1011', 'Never-loaned tablet', 'TABLET', NULL, 6, 22),
    (21, 'CMC-1012', 'Bronze mirror', 'MIRROR', NULL, 6, 5),
    (22, 'CMC-1013', 'Stone amphora', 'VESSEL', NULL, 6, 22),
    (23, 'CMC-1010-F1', 'Mask strap fragment', 'FRAGMENT', 19, 16, 2),
    (24, 'CMC-1014', 'Ivory comb', 'IVORY', NULL, 6, 5),
    (30, 'STATUE-1', 'Statue', 'STATUE', NULL, 21, 5),
    (31, 'STATUE-BODY', 'Statue body', 'FRAGMENT', 30, 21, 5),
    (32, 'STATUE-HEAD', 'Statue head', 'FRAGMENT', 30, 22, 24),
    (33, 'STATUE-EYE', 'Statue eye', 'FRAGMENT', 32, 23, 25),
    (34, NULL, 'Statue arm', 'FRAGMENT', 30, NULL, NULL),
    (35, 'M2-VASE-1', 'Member 2 vase', 'VESSEL', NULL, 21, 5),
    (36, 'M2-VASE-P1', 'Member 2 vase part 1', 'FRAGMENT', 35, 21, 5),
    (37, 'M2-VASE-P2', 'Member 2 vase part 2', 'FRAGMENT', 35, 21, 5),
    (38, NULL, 'Member 2 vase part 3', 'FRAGMENT', 35, NULL, NULL);

-- source: 15 rows
INSERT INTO dbo.[source] (source_id, title, source_type, author, pub_year, reference, reliability) VALUES
    (1, 'Lepke sale catalogue', 'CATALOGUE', 'R. Lepke', 1935, 'Lot 214', 'HIGH'),
    (2, 'Kaufmann letter', 'LETTER', 'L. Kaufmann', 1946, 'Family papers', 'MEDIUM'),
    (3, 'State inventory', 'INVENTORY', NULL, 1938, 'File 12', 'HIGH'),
    (4, 'Weber inventory', 'INVENTORY', 'H. Weber', 1919, 'House list', 'MEDIUM'),
    (5, 'Anna Weber oral interview', 'INTERVIEW', 'Anna Weber', 1980, 'Tape 3', 'LOW'),
    (6, 'City Museum accession register', 'ARCHIVE', NULL, 1960, 'Register A', 'HIGH'),
    (7, 'Conservation report 1962', 'ARCHIVE', 'Conservator A', 1962, 'Cons-62', 'HIGH'),
    (8, 'Bronze Age Europe catalogue', 'CATALOGUE', NULL, 2018, 'Exhibition catalogue', 'HIGH'),
    (9, 'Touring loan agreement 2018', 'ARCHIVE', NULL, 2018, 'Loan-18', 'HIGH'),
    (10, 'British Museum fragment record', 'ARCHIVE', NULL, 2005, 'BM-Frag', 'HIGH'),
    (11, 'Louvre fragment record', 'ARCHIVE', NULL, 2007, 'Louvre-Frag', 'MEDIUM'),
    (12, 'Galerie Hartmann invoice copy', 'ARCHIVE', NULL, 1952, 'Invoice H-52', 'MEDIUM'),
    (13, 'Dealer stock book', 'ARCHIVE', NULL, 1925, 'Stock book', 'LOW'),
    (14, 'University Museum annual report', 'BOOK', NULL, 1975, 'Annual report', 'MEDIUM'),
    (15, 'Restitution file', 'ARCHIVE', NULL, 1946, 'Rest-46', 'HIGH');

-- event: 36 rows
INSERT INTO dbo.[event] (event_id, object_id, event_type, year_from, year_to, location_id, notes) VALUES
    (1, 1, 'ACQUISITION', 1938, 1938, 7, 'Vase confiscated'),
    (2, 8, 'ACQUISITION', 1938, 1938, 7, 'Pendant confiscated'),
    (9, 1, 'ACQUISITION', 1935, 1937, 9, 'Sale of the vase to Kaufmann; year disputed'),
    (30, 1, 'ACQUISITION', 1952, 1952, 7, 'Vase reaches Galerie Hartmann; seller unknown'),
    (7, 1, 'ACQUISITION', 1960, 1960, 2, 'City Museum buys the vase'),
    (31, 2, 'ACQUISITION', 1946, 1946, 2, 'Panel given to City Museum'),
    (32, 7, 'ACQUISITION', 1936, 1936, 2, 'Plate given to City Museum'),
    (33, 9, 'ACQUISITION', 1946, 1946, 9, 'Drawing inherited by Anna Weber'),
    (34, 19, 'ACQUISITION', 1900, 1900, 2, 'Mask inherited by Example Family'),
    (35, 20, 'ACQUISITION', 1910, 1910, 2, 'Tablet bought by City Museum'),
    (36, 21, 'ACQUISITION', 1950, 1950, 2, 'Mirror bought by City Museum'),
    (37, 22, 'ACQUISITION', 1960, 1960, 2, 'Amphora given by Weber heirs'),
    (38, 4, 'ACQUISITION', 1910, 1910, 2, 'Chest bought by City Museum'),
    (39, 5, 'ACQUISITION', 1925, 1925, 2, 'Bowl given to City Museum'),
    (40, 3, 'ACQUISITION', 1900, 1900, 2, 'Marble head bought by City Museum'),
    (8, 1, 'LOAN', 1995, 1996, 11, 'Vase lent to London'),
    (41, 1, 'LOAN', 2001, 2001, 14, 'Vase lent to Paris'),
    (42, 1, 'LOAN', 2018, 2019, 7, 'Touring loan: Berlin, London, Paris'),
    (43, 1, 'LOAN', 2022, 2022, 17, 'Vase lent to New York'),
    (44, 19, 'LOAN', 2026, 2026, 2, 'Mask touring loan: Cairo, Alexandria, Luxor'),
    (56, 19, 'LOAN', 2026, 2026, 25, 'Mask research loan, no exhibition'),
    (45, 2, 'LOAN', 2010, 2010, 11, 'Panel lent to London'),
    (46, 4, 'LOAN', 2015, 2015, 17, 'Chest lent to New York'),
    (47, 8, 'LOAN', 2020, 2020, 14, 'Pendant lent to Paris'),
    (48, 9, 'LOAN', 2024, 2024, 11, 'Drawing lent by Anna Weber estate'),
    (49, 5, 'LOAN', 2019, 2019, 2, 'Bowl lent to University Museum'),
    (3, 1, 'RESTORATION', 1962, 1962, 2, 'First vase restoration'),
    (4, 1, 'RESTORATION', 1984, 1984, 2, 'Second vase restoration'),
    (5, 1, 'RESTORATION', 2009, 2009, 2, 'Third vase restoration, two conservators'),
    (6, 3, 'RESTORATION', 1990, 1990, 2, 'Marble head cleaned'),
    (50, 2, 'RESTORATION', 1970, 1970, 2, 'Panel consolidated'),
    (51, 4, 'RESTORATION', 1980, 1980, 19, 'Chest repaint stabilised'),
    (52, 5, 'RESTORATION', 1995, 1995, 2, 'Bowl polished'),
    (53, 8, 'RESTORATION', 2005, 2005, 2, 'Pendant clasp repaired'),
    (54, 19, 'RESTORATION', 2012, 2012, 19, 'Mask strap repaired'),
    (55, 21, 'RESTORATION', 2016, 2016, 2, 'Mirror surface treated by two conservators');

-- acquisition: 15 rows
INSERT INTO dbo.acquisition (event_id, event_type, object_id, method, to_party_id, from_party_id, price_amount, currency) VALUES
    (1, 'ACQUISITION', 1, 'CONFISCATION', 4, 3, NULL, NULL),
    (2, 'ACQUISITION', 8, 'CONFISCATION', 4, 2, NULL, NULL),
    (9, 'ACQUISITION', 1, 'PURCHASE', 2, 1, NULL, NULL),
    (30, 'ACQUISITION', 1, 'PURCHASE', 5, NULL, NULL, NULL),
    (7, 'ACQUISITION', 1, 'PURCHASE', 6, 5, 45000, 'EUR'),
    (31, 'ACQUISITION', 2, 'GIFT', 6, 7, NULL, NULL),
    (32, 'ACQUISITION', 7, 'GIFT', 6, 3, NULL, NULL),
    (33, 'ACQUISITION', 9, 'INHERITANCE', 7, 1, NULL, NULL),
    (34, 'ACQUISITION', 19, 'INHERITANCE', 13, NULL, NULL, NULL),
    (35, 'ACQUISITION', 20, 'PURCHASE', 6, 17, 1200, 'EUR'),
    (36, 'ACQUISITION', 21, 'PURCHASE', 6, 2, 8000, 'EUR'),
    (37, 'ACQUISITION', 22, 'GIFT', 6, 18, NULL, NULL),
    (38, 'ACQUISITION', 4, 'PURCHASE', 6, 17, 3000, 'EUR'),
    (39, 'ACQUISITION', 5, 'GIFT', 6, 7, NULL, NULL),
    (40, 'ACQUISITION', 3, 'PURCHASE', 6, 17, 5000, 'EUR');

-- loan: 11 rows
INSERT INTO dbo.loan (event_id, event_type, lender_id, borrower_id, insurance_value) VALUES
    (8, 'LOAN', 6, 10, 200000),
    (41, 'LOAN', 6, 11, 220000),
    (42, 'LOAN', 6, 10, 250000),
    (43, 'LOAN', 6, 12, 260000),
    (44, 'LOAN', 13, 16, 50000),
    (56, 'LOAN', 13, 16, 50000),
    (45, 'LOAN', 6, 10, 80000),
    (46, 'LOAN', 6, 12, 90000),
    (47, 'LOAN', 6, 11, 150000),
    (48, 'LOAN', 7, 10, 30000),
    (49, 'LOAN', 6, 16, 40000);

-- restoration: 10 rows
INSERT INTO dbo.restoration (event_id, event_type, treatment, condition_before, condition_after) VALUES
    (3, 'RESTORATION', 'Corrosion removed', 'corroded', 'stable'),
    (4, 'RESTORATION', 'Handle reattached', 'handle loose', 'stable'),
    (5, 'RESTORATION', 'Surface cleaned and lacquered', 'tarnished', 'stable'),
    (6, 'RESTORATION', 'Surface cleaned', 'soiled', 'clean'),
    (50, 'RESTORATION', 'Ivory consolidated', 'cracked', 'stable'),
    (51, 'RESTORATION', 'Paint stabilised', 'flaking', 'stable'),
    (52, 'RESTORATION', 'Polished', 'tarnished', 'bright'),
    (53, 'RESTORATION', 'Clasp repaired', 'clasp broken', 'working'),
    (54, 'RESTORATION', 'Strap repaired', 'strap torn', 'stable'),
    (55, 'RESTORATION', 'Mirror surface treated', 'clouded', 'clear');

-- exhibition: 15 rows
INSERT INTO dbo.exhibition (exhibition_id, title, start_date, end_date, venue_location_id, organiser_id) VALUES
    (1, 'Bronze Age Europe (Berlin)', '2018-03-01', '2018-06-30', 21, 10),
    (2, 'Bronze Age Europe (London)', '2018-08-01', '2018-11-30', 12, 10),
    (3, 'Bronze Age Europe (Paris)', '2019-01-15', '2019-04-15', 15, 11),
    (4, 'Ancient Bronzes', '1995-10-01', '1996-02-01', 12, 10),
    (5, 'Treasures of the Mediterranean', '2001-05-01', '2001-09-30', 15, 11),
    (6, 'Bronze Masterpieces', '2022-03-01', '2022-07-31', 18, 12),
    (7, 'Cairo Faces', '2026-01-10', '2026-03-01', 3, 16),
    (8, 'Alexandria Faces', '2026-04-01', '2026-05-15', 19, 16),
    (9, 'Luxor Faces', '2026-06-01', '2026-07-15', 20, 16),
    (10, 'Ivory and Gold', '2010-02-01', '2010-06-30', 12, 10),
    (11, 'Gold of Antiquity', '2020-03-01', '2020-08-31', 15, 11),
    (12, 'Painted Wood', '2015-04-01', '2015-09-30', 18, 12),
    (13, 'Silver Vessels', '2019-05-01', '2019-10-31', 3, 16),
    (14, 'Harbour Drawings', '2024-02-01', '2024-06-30', 12, 10),
    (15, 'City Museum Highlights', '2025-01-15', '2025-12-31', 3, 6);

-- ownership_period: 26 rows
INSERT INTO dbo.ownership_period (period_id, object_id, owner_id, start_from, start_to, end_from, end_to, is_ongoing, certainty, start_event_id, end_event_id) VALUES
    (1, 1, 1, NULL, NULL, 1915, 1925, 0, 'PROBABLE', NULL, NULL),
    (2, 1, 2, 1935, 1937, 1937, 1937, 0, 'POSSIBLE', 9, NULL),
    (3, 1, 3, 1937, 1937, 1938, 1938, 0, 'PROBABLE', NULL, 1),
    (4, 1, 4, 1938, 1938, 1939, 1939, 0, 'CERTAIN', 1, NULL),
    (5, 1, 5, 1952, 1952, 1960, 1960, 0, 'DOUBTFUL', 30, 7),
    (6, 1, 6, 1960, 1960, NULL, NULL, 1, 'CERTAIN', 7, NULL),
    (7, 2, 2, 1920, 1920, 1938, 1938, 0, 'PROBABLE', NULL, NULL),
    (8, 2, 6, 1946, 1946, NULL, NULL, 1, 'CERTAIN', 31, NULL),
    (9, 3, 6, 1900, 1900, NULL, NULL, 1, 'CERTAIN', 40, NULL),
    (10, 4, 6, 1910, 1910, NULL, NULL, 1, 'CERTAIN', 38, NULL),
    (11, 5, 6, 1925, 1925, NULL, NULL, 1, 'CERTAIN', 39, NULL),
    (12, 7, 3, 1930, 1930, 1936, 1936, 0, 'PROBABLE', NULL, 32),
    (13, 7, 6, 1936, 1936, NULL, NULL, 1, 'CERTAIN', 32, NULL),
    (14, 8, 2, 1925, 1925, 1940, 1940, 0, 'PROBABLE', NULL, 2),
    (15, 8, 4, 1938, 1938, 1946, 1946, 0, 'CERTAIN', 2, NULL),
    (16, 8, 6, 1946, 1946, NULL, NULL, 1, 'CERTAIN', NULL, NULL),
    (17, 9, 7, 1946, 1946, NULL, NULL, 1, 'PROBABLE', 33, NULL),
    (18, 19, 13, 1900, 1900, NULL, NULL, 1, 'PROBABLE', 34, NULL),
    (19, 20, 6, 1910, 1910, NULL, NULL, 1, 'CERTAIN', 35, NULL),
    (20, 21, 2, 1920, 1920, 1950, 1950, 0, 'PROBABLE', NULL, 36),
    (21, 21, 6, 1950, 1950, NULL, NULL, 1, 'CERTAIN', 36, NULL),
    (22, 22, 1, 1900, 1900, 1960, 1960, 0, 'PROBABLE', NULL, 37),
    (23, 22, 6, 1960, 1960, NULL, NULL, 1, 'CERTAIN', 37, NULL),
    (24, 24, 6, 1900, 1900, NULL, NULL, 1, 'CERTAIN', NULL, NULL),
    (25, 30, 21, 1900, 1900, NULL, NULL, 1, 'PROBABLE', NULL, NULL),
    (26, 35, 21, 1900, 1900, NULL, NULL, 1, 'PROBABLE', NULL, NULL);

-- claim: 38 rows
INSERT INTO dbo.claim (claim_id, source_id, object_id, claim_type, owner_party_id, event_id, start_from, start_to, end_from, end_to, confidence, wording, page_ref) VALUES
    (1, 1, 1, 'OWNERSHIP', 2, NULL, 1935, 1935, 1938, 1938, 'PROBABLE', 'Kaufmann collection', 'p. 12'),
    (2, 2, 1, 'OWNERSHIP', 3, NULL, 1936, 1936, 1939, 1939, 'POSSIBLE', 'Becker had it, I believe', 'letter 4'),
    (3, 3, 1, 'OWNERSHIP', 4, NULL, 1938, 1938, 1939, 1939, 'CERTAIN', 'seized 1938', 'File 12'),
    (4, 2, 1, 'OWNERSHIP', 2, NULL, 1937, 1937, 1938, 1938, 'DOUBTFUL', 'mine only from 1937, I think', 'letter 4'),
    (5, 1, 2, 'OWNERSHIP', 2, NULL, 1920, 1920, 1938, 1938, 'PROBABLE', 'Kaufmann panel', 'p. 31'),
    (6, 2, 2, 'OWNERSHIP', 3, NULL, 1930, 1930, 1935, 1935, 'POSSIBLE', 'Becker showed the panel', 'letter 7'),
    (7, 2, 8, 'OWNERSHIP', 2, NULL, 1925, 1925, 1940, 1940, 'PROBABLE', 'my pendant', 'letter 2'),
    (8, 3, 8, 'OWNERSHIP', 4, NULL, 1938, 1938, 1946, 1946, 'CERTAIN', 'pendant seized', 'File 12'),
    (9, 1, 7, 'OWNERSHIP', 3, NULL, 1930, 1930, 1936, 1936, 'PROBABLE', 'Becker plate', 'p. 40'),
    (10, 3, 7, 'OWNERSHIP', 6, NULL, 1936, 1936, 1950, 1950, 'CERTAIN', 'to City Museum 1936', 'File 20'),
    (11, 4, 1, 'OWNERSHIP', 1, NULL, NULL, NULL, 1915, 1925, 'CERTAIN', 'family vase, until about 1920', 'House list'),
    (12, 5, 2, 'OWNERSHIP', 1, NULL, NULL, NULL, 1930, 1930, 'DOUBTFUL', 'the panel stayed with us', 'Tape 3'),
    (13, 5, 1, 'OWNERSHIP', 5, NULL, 1952, 1952, 1960, 1960, 'POSSIBLE', 'Hartmann had the vase later', 'Tape 3'),
    (14, 1, 1, 'EVENT', NULL, 9, 1935, 1935, NULL, NULL, 'PROBABLE', 'sold in 1935', 'p. 12'),
    (15, 2, 1, 'EVENT', NULL, 9, 1937, 1937, NULL, NULL, 'POSSIBLE', 'I bought it in 1937', 'letter 4'),
    (16, 3, 1, 'EVENT', NULL, 9, 1935, 1937, NULL, NULL, 'DOUBTFUL', 'sold in the mid-1930s', 'File 12'),
    (17, 5, 1, 'EVENT', NULL, 3, 1962, 1962, NULL, NULL, 'POSSIBLE', 'repaired in 1962', 'Tape 3'),
    (18, 6, 1, 'OWNERSHIP', 6, NULL, 1960, 1960, NULL, NULL, 'CERTAIN', 'accessioned 1960', 'Register A'),
    (19, 6, 2, 'OWNERSHIP', 6, NULL, 1946, 1946, NULL, NULL, 'CERTAIN', 'panel accessioned 1946', 'Register A'),
    (20, 6, 3, 'OWNERSHIP', 6, NULL, 1900, 1900, NULL, NULL, 'CERTAIN', 'marble head accessioned 1900', 'Register A'),
    (21, 13, 4, 'OWNERSHIP', 6, NULL, 1910, 1910, NULL, NULL, 'PROBABLE', 'chest sold to City Museum', 'Stock book'),
    (22, 6, 5, 'OWNERSHIP', 6, NULL, 1925, 1925, NULL, NULL, 'CERTAIN', 'bowl accessioned 1925', 'Register A'),
    (23, 15, 8, 'OWNERSHIP', 6, NULL, 1946, 1946, NULL, NULL, 'CERTAIN', 'pendant returned to City Museum', 'Rest-46'),
    (24, 5, 9, 'OWNERSHIP', 7, NULL, 1946, 1946, NULL, NULL, 'POSSIBLE', 'the drawing came to me', 'Tape 3'),
    (25, 14, 19, 'OWNERSHIP', 13, NULL, 1900, 1900, NULL, NULL, 'PROBABLE', 'mask kept by Example Family', 'Annual report'),
    (26, 6, 20, 'OWNERSHIP', 6, NULL, 1910, 1910, NULL, NULL, 'CERTAIN', 'tablet accessioned 1910', 'Register A'),
    (27, 2, 21, 'OWNERSHIP', 2, NULL, 1920, 1920, 1950, 1950, 'PROBABLE', 'my bronze mirror', 'letter 6'),
    (28, 6, 21, 'OWNERSHIP', 6, NULL, 1950, 1950, NULL, NULL, 'CERTAIN', 'mirror accessioned 1950', 'Register A'),
    (29, 4, 22, 'OWNERSHIP', 1, NULL, 1900, 1900, 1960, 1960, 'PROBABLE', 'stone amphora in the house', 'House list'),
    (30, 6, 22, 'OWNERSHIP', 6, NULL, 1960, 1960, NULL, NULL, 'CERTAIN', 'amphora accessioned 1960', 'Register A'),
    (31, 9, 1, 'EVENT', NULL, 42, 2018, 2018, NULL, NULL, 'CERTAIN', 'touring loan starts 2018', 'Loan-18'),
    (32, 7, 1, 'EVENT', NULL, 3, 1962, 1962, NULL, NULL, 'CERTAIN', 'restored in 1962', 'Cons-62'),
    (33, 10, 11, 'OWNERSHIP', 10, NULL, 2005, 2005, NULL, NULL, 'POSSIBLE', 'vase lid held here', 'BM-Frag'),
    (34, 11, 12, 'OWNERSHIP', 11, NULL, 2007, 2007, NULL, NULL, 'POSSIBLE', 'vase base held here', 'Louvre-Frag'),
    (35, 12, 1, 'OWNERSHIP', 5, NULL, 1952, 1952, 1960, 1960, 'POSSIBLE', 'Hartmann invoice copy', 'Invoice H-52'),
    (36, 6, 24, 'OWNERSHIP', 6, NULL, 1900, 1900, NULL, NULL, 'CERTAIN', 'ivory comb accessioned 1900', 'Register A'),
    (37, 14, 30, 'OWNERSHIP', 21, NULL, 1900, 1900, NULL, NULL, 'PROBABLE', 'statue kept by Institution A', 'Annual report'),
    (38, 14, 35, 'OWNERSHIP', 21, NULL, 1900, 1900, NULL, NULL, 'PROBABLE', 'vase kept by Institution A', 'Annual report');

-- period_evidence: 29 rows
INSERT INTO dbo.period_evidence (period_id, claim_id, stance) VALUES
    (2, 1, 'SUPPORTS'),
    (2, 2, 'CONTRADICTS'),
    (3, 2, 'SUPPORTS'),
    (4, 3, 'SUPPORTS'),
    (1, 11, 'SUPPORTS'),
    (5, 13, 'SUPPORTS'),
    (7, 5, 'SUPPORTS'),
    (7, 12, 'CONTRADICTS'),
    (12, 9, 'SUPPORTS'),
    (13, 10, 'SUPPORTS'),
    (14, 7, 'SUPPORTS'),
    (15, 8, 'SUPPORTS'),
    (6, 18, 'SUPPORTS'),
    (8, 19, 'SUPPORTS'),
    (9, 20, 'SUPPORTS'),
    (10, 21, 'SUPPORTS'),
    (11, 22, 'SUPPORTS'),
    (16, 23, 'SUPPORTS'),
    (17, 24, 'SUPPORTS'),
    (18, 25, 'SUPPORTS'),
    (19, 26, 'SUPPORTS'),
    (20, 27, 'SUPPORTS'),
    (21, 28, 'SUPPORTS'),
    (22, 29, 'SUPPORTS'),
    (23, 30, 'SUPPORTS'),
    (5, 35, 'SUPPORTS'),
    (24, 36, 'SUPPORTS'),
    (25, 37, 'SUPPORTS'),
    (26, 38, 'SUPPORTS');

-- loan_exhibition: 14 rows
INSERT INTO dbo.loan_exhibition (loan_event_id, exhibition_id) VALUES
    (8, 4),
    (41, 5),
    (42, 1),
    (42, 2),
    (42, 3),
    (43, 6),
    (44, 7),
    (44, 8),
    (44, 9),
    (45, 10),
    (46, 12),
    (47, 11),
    (48, 14),
    (49, 13);

-- restoration_conservator: 12 rows
INSERT INTO dbo.restoration_conservator (event_id, conservator_id, role) VALUES
    (3, 8, 'lead'),
    (4, 9, 'lead'),
    (5, 8, 'lead'),
    (5, 9, 'assistant'),
    (6, 8, 'lead'),
    (50, 14, 'lead'),
    (51, 15, 'lead'),
    (52, 14, 'lead'),
    (53, 8, 'lead'),
    (54, 15, 'lead'),
    (55, 14, 'lead'),
    (55, 15, 'assistant');

COMMIT TRANSACTION;
