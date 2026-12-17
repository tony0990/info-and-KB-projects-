-- TEST DATA ONLY (invented). NOT the team's 02_sample_data.sql.
-- Parties, objects, events 1-8, periods 1-17, claims 1-10 and the first four evidence rows are
-- copied from Member 3's test data, so Parts 4 and 5 tell the same vase story. One change:
-- claim 4 (Kaufmann letter) is 1937-1938, not 1935-1937, to agree with the same letter's
-- sale date of 1937 (claim 15). Q3 returns the same pairs either way.
-- Added for Member 4: source details, wording/page_ref, claims 11-17, the disputed sale
-- (event 9) and more evidence links.
--  * Q3: 6 pairs, incl. (5,12): claim 12 has no start year but 'until 1930' still
--    contradicts Kaufmann 1920-1938. Same-year handover (9/10) and claim 11 must NOT appear.
--  * Q9: claim 2 (MEDIUM reliability) before claim 12 (LOW).
--  * Q10: sale dated 1935 vs 1937 (claims 14/15); claim 16 (1935-1937) overlaps both.
-- SQL Server (T-SQL) version: converted from the PostgreSQL original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

BEGIN TRANSACTION;
INSERT INTO party VALUES
 (1,'Weber family','FAMILY'),(2,'Ludwig Kaufmann','PERSON'),(3,'Becker','PERSON'),
 (4,'German Reich','INSTITUTION'),(5,'Galerie Hartmann','INSTITUTION'),
 (6,'City Museum','INSTITUTION'),(7,'Anna Weber','PERSON');
INSERT INTO museum_object VALUES
 (1,'CMC-1001','Bronze vase',NULL),(2,'CMC-1002','Carved ivory panel',NULL),
 (3,'CMC-1003','Marble head',NULL),(4,'CMC-1004','Painted wooden chest',NULL),
 (5,'CMC-1005','Silver bowl',NULL),(7,'CMC-1007','Ceramic plate',NULL),
 (8,'CMC-1008','Gold pendant',NULL),(9,'CMC-1009','Ink drawing of a harbour',NULL);
INSERT INTO [event] (event_id,object_id,event_type,year_from,year_to,notes) VALUES
 (1,1,'ACQUISITION',1938,1938,NULL),(2,8,'ACQUISITION',1938,1938,NULL),
 (3,1,'RESTORATION',1962,1962,NULL),(4,1,'RESTORATION',1984,1984,NULL),
 (5,1,'RESTORATION',2009,2009,NULL),(6,3,'RESTORATION',1990,1990,NULL),
 (7,1,'ACQUISITION',1960,1960,NULL),(8,1,'LOAN',1995,1996,NULL),
 (9,1,'ACQUISITION',1935,1937,'Sale of the vase to Kaufmann; year disputed');
INSERT INTO ownership_period VALUES
 (1,1,1,NULL,NULL,1915,1925,0,'PROBABLE',NULL,NULL),(2,1,2,1935,1937,1937,1937,0,'POSSIBLE',NULL,NULL),
 (3,1,3,1937,1937,1938,1938,0,'PROBABLE',NULL,1),(4,1,4,1938,1938,1939,1939,0,'CERTAIN',1,NULL),
 (5,1,5,1952,1952,1960,1960,0,'DOUBTFUL',NULL,7),(6,1,6,1960,1960,NULL,NULL,1,'CERTAIN',7,NULL),
 (7,2,2,1920,1920,1938,1938,0,'PROBABLE',NULL,NULL),(8,2,6,1946,1946,NULL,NULL,1,'CERTAIN',NULL,NULL),
 (9,3,6,1900,1900,NULL,NULL,1,'CERTAIN',NULL,NULL),(10,4,6,1910,1910,NULL,NULL,1,'CERTAIN',NULL,NULL),
 (11,5,6,1925,1925,NULL,NULL,1,'CERTAIN',NULL,NULL),(12,7,3,1930,1930,1936,1936,0,'PROBABLE',NULL,NULL),
 (13,7,6,1936,1936,NULL,NULL,1,'CERTAIN',NULL,NULL),(14,8,2,1925,1925,1940,1940,0,'PROBABLE',NULL,2),
 (15,8,4,1938,1938,1946,1946,0,'CERTAIN',2,NULL),(16,8,6,1946,1946,NULL,NULL,1,'CERTAIN',NULL,NULL),
 (17,9,7,1946,1946,NULL,NULL,1,'CERTAIN',NULL,NULL);
INSERT INTO [source] VALUES
 (1,'Lepke sale catalogue','CATALOGUE','R. Lepke',1935,'Lot 214','HIGH'),
 (2,'Kaufmann letter','LETTER','L. Kaufmann',1946,'Family papers','MEDIUM'),
 (3,'State inventory','INVENTORY',NULL,1938,'File 12','HIGH'),
 (4,'Weber inventory','INVENTORY','H. Weber',1919,'House list','MEDIUM'),
 (5,'Anna Weber oral interview','INTERVIEW','Anna Weber',1980,'Tape 3','LOW');
INSERT INTO claim
 (claim_id,source_id,object_id,claim_type,owner_party_id,event_id,
  start_from,start_to,end_from,end_to,confidence,wording,page_ref) VALUES
 (1,1,1,'OWNERSHIP',2,NULL,1935,1935,1938,1938,'PROBABLE','Kaufmann collection','p. 12'),
 (2,2,1,'OWNERSHIP',3,NULL,1936,1936,1939,1939,'POSSIBLE','Becker had it, I believe','letter 4'),
 (3,3,1,'OWNERSHIP',4,NULL,1938,1938,1939,1939,'CERTAIN','seized 1938','File 12'),
 (4,2,1,'OWNERSHIP',2,NULL,1937,1937,1938,1938,'DOUBTFUL','mine only from 1937, I think','letter 4'),
 (5,1,2,'OWNERSHIP',2,NULL,1920,1920,1938,1938,'PROBABLE','Kaufmann panel','p. 31'),
 (6,2,2,'OWNERSHIP',3,NULL,1930,1930,1935,1935,'POSSIBLE','Becker showed the panel','letter 7'),
 (7,2,8,'OWNERSHIP',2,NULL,1925,1925,1940,1940,'PROBABLE','my pendant','letter 2'),
 (8,3,8,'OWNERSHIP',4,NULL,1938,1938,1946,1946,'CERTAIN','pendant seized','File 12'),
 (9,1,7,'OWNERSHIP',3,NULL,1930,1930,1936,1936,'PROBABLE','Becker plate','p. 40'),
 (10,3,7,'OWNERSHIP',6,NULL,1936,1936,1950,1950,'CERTAIN','to City Museum 1936','File 20'),
 (11,4,1,'OWNERSHIP',1,NULL,NULL,NULL,1915,1925,'CERTAIN','family vase, until about 1920','House list'),
 (12,5,2,'OWNERSHIP',1,NULL,NULL,NULL,1930,1930,'DOUBTFUL','the panel stayed with us','Tape 3'),
 (13,5,1,'OWNERSHIP',5,NULL,1952,1952,1960,1960,'POSSIBLE','Hartmann had the vase later','Tape 3'),
 (14,1,1,'EVENT',NULL,9,1935,1935,NULL,NULL,'PROBABLE','sold in 1935','p. 12'),
 (15,2,1,'EVENT',NULL,9,1937,1937,NULL,NULL,'POSSIBLE','I bought it in 1937','letter 4'),
 (16,3,1,'EVENT',NULL,9,1935,1937,NULL,NULL,'DOUBTFUL','sold in the mid-1930s','File 12'),
 (17,5,1,'EVENT',NULL,3,1962,1962,NULL,NULL,'POSSIBLE','repaired in 1962','Tape 3');
INSERT INTO period_evidence VALUES
 (2,1,'SUPPORTS'),(2,2,'CONTRADICTS'),(3,2,'SUPPORTS'),(4,3,'SUPPORTS'),
 (1,11,'SUPPORTS'),(5,13,'SUPPORTS'),(7,5,'SUPPORTS'),(7,12,'CONTRADICTS'),
 (12,9,'SUPPORTS'),(13,10,'SUPPORTS'),(14,7,'SUPPORTS'),(15,8,'SUPPORTS');
COMMIT;
