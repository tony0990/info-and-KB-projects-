-- TEST DATA ONLY (invented). NOT the team's 02_sample_data.sql. Load in one transaction.
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

BEGIN TRANSACTION;
INSERT INTO location VALUES (1,'Cairo','CITY',NULL);
INSERT INTO party VALUES (1,'Weber family','FAMILY'),(2,'Ludwig Kaufmann','PERSON'),(3,'Becker','PERSON'),
 (4,'German Reich','INSTITUTION'),(5,'Galerie Hartmann','INSTITUTION'),(6,'City Museum','INSTITUTION'),
 (7,'Anna Weber','PERSON'),(8,'Conservator A','PERSON'),(9,'Studio B','INSTITUTION'),
 (10,'North Museum','INSTITUTION'),(11,'South Museum','INSTITUTION');
INSERT INTO person (party_id) VALUES (2),(3),(7),(8);
INSERT INTO institution (party_id,institution_type,location_id) VALUES (4,'STATE',NULL),(5,'DEALER',NULL),
 (6,'MUSEUM',1),(9,'STUDIO',NULL),(10,'MUSEUM',NULL),(11,'MUSEUM',NULL);
INSERT INTO conservator VALUES (8,'metals'),(9,'metals');
INSERT INTO museum_object (object_id,accession_no,title,parent_object_id,holder_id) VALUES
 (1,'CMC-1001','Bronze vase',NULL,6),(2,'CMC-1002','Carved ivory panel',NULL,6),(3,'CMC-1003','Marble head',NULL,6),
 (4,'CMC-1004','Painted wooden chest',NULL,6),(5,'CMC-1005','Silver bowl',NULL,6),(6,'CMC-1006','Bronze helmet',NULL,6),
 (7,'CMC-1007','Ceramic plate',NULL,6),(8,'CMC-1008','Gold pendant',NULL,6),(9,'CMC-1009','Ink drawing of a harbour',NULL,NULL),
 (10,'CMC-1001-F1','Vase handle',1,6),(11,'CMC-1001-F2','Vase lid',1,10),(12,'CMC-1001-F3','Vase base',1,11),
 (13,NULL,'Base sherd, holder unknown',12,NULL),(14,'CMC-1001-F4','Vase rim',1,10),
 (15,'CMC-1004-F1','Chest lid',4,6),(16,'CMC-1004-F2','Chest panel',4,10),
 (17,'CMC-1005-F1','Bowl foot',5,6),(18,'CMC-1005-F2','Bowl handle',5,6);
INSERT INTO [event] (event_id,object_id,event_type,year_from,year_to) VALUES
 (1,1,'ACQUISITION',1938,1938),(2,8,'ACQUISITION',1938,1938),(3,1,'RESTORATION',1962,1962),
 (4,1,'RESTORATION',1984,1984),(5,1,'RESTORATION',2009,2009),(6,3,'RESTORATION',1990,1990),
 (7,1,'ACQUISITION',1960,1960),(8,1,'LOAN',1995,1996);
INSERT INTO acquisition (event_id,method,to_party_id,from_party_id) VALUES
 (1,'CONFISCATION',4,3),(2,'CONFISCATION',4,2),(7,'PURCHASE',6,5);
INSERT INTO restoration (event_id) VALUES (3),(4),(5),(6);
INSERT INTO loan (event_id,lender_id,borrower_id) VALUES (8,6,10);
INSERT INTO restoration_conservator VALUES (3,8,'lead'),(4,9,'lead'),(5,8,'lead'),(5,9,'assistant'),(6,8,'lead');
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
INSERT INTO [source] VALUES (1,'Lepke sale catalogue'),(2,'Kaufmann letter'),(3,'State inventory');
INSERT INTO claim (claim_id,source_id,object_id,claim_type,owner_party_id,start_from,start_to,end_from,end_to,confidence) VALUES
 (1,1,1,'OWNERSHIP',2,1935,1935,1938,1938,'PROBABLE'),(2,2,1,'OWNERSHIP',3,1936,1936,1939,1939,'POSSIBLE'),
 (3,3,1,'OWNERSHIP',4,1938,1938,1939,1939,'CERTAIN'),(4,2,1,'OWNERSHIP',2,1935,1935,1937,1937,'DOUBTFUL'),
 (5,1,2,'OWNERSHIP',2,1920,1920,1938,1938,'PROBABLE'),(6,2,2,'OWNERSHIP',3,1930,1930,1935,1935,'POSSIBLE'),
 (7,2,8,'OWNERSHIP',2,1925,1925,1940,1940,'PROBABLE'),(8,3,8,'OWNERSHIP',4,1938,1938,1946,1946,'CERTAIN'),
 (9,1,7,'OWNERSHIP',3,1930,1930,1936,1936,'PROBABLE'),(10,3,7,'OWNERSHIP',6,1936,1936,1950,1950,'CERTAIN');
INSERT INTO period_evidence VALUES (2,1,'SUPPORTS'),(2,2,'CONTRADICTS'),(3,2,'SUPPORTS'),(4,3,'SUPPORTS');
COMMIT;
