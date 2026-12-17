-- Member 2 awkward-case rows, for Member 6 to merge into 02_sample_data.sql (renumber IDs if they clash).
-- SQL Server (T-SQL) version: converted from the SQLite original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

INSERT INTO location VALUES
(1,'Egypt','COUNTRY',NULL),(2,'Cairo','CITY',1),(3,'Museum X site','SITE',2),
(4,'Main building','BUILDING',3),(5,'Gallery 4','ROOM',4),
(6,'Alexandria','CITY',1),(7,'Harbour museum','SITE',6),(8,'Luxor','CITY',1),
(9,'University museum','SITE',2);
INSERT INTO party VALUES
(101,'Institution A','INSTITUTION'),(102,'Institution B','INSTITUTION'),
(103,'Institution C','INSTITUTION'),(104,'University Museum','INSTITUTION'),
(201,'Example Family','FAMILY');
INSERT INTO institution VALUES
(101,'MUSEUM',3),(102,'MUSEUM',7),(103,'MUSEUM',9),(104,'MUSEUM',9);
INSERT INTO museum_object VALUES
(1,'STATUE-1','Statue','STATUE',NULL,101,5),
(2,'STATUE-BODY','Statue body','FRAGMENT',1,101,5),
(3,'STATUE-HEAD','Statue head','FRAGMENT',1,102,7),
(4,'STATUE-EYE','Statue eye','FRAGMENT',3,103,9),
(5,NULL,'Statue arm','FRAGMENT',1,NULL,NULL),
(10,'VASE-1','Vase','VESSEL',NULL,101,5),
(11,'VASE-P1','Vase part 1','FRAGMENT',10,101,5),
(12,'VASE-P2','Vase part 2','FRAGMENT',10,101,5),
(13,NULL,'Vase part 3','FRAGMENT',10,NULL,NULL),
(20,'MASK-1','Mask','MASK',NULL,104,9),
(30,'TABLET-1','Never-loaned tablet','TABLET',NULL,101,5);
INSERT INTO exhibition VALUES
(501,'Cairo Faces','2026-01-10','2026-03-01',3,104),
(502,'Alexandria Faces','2026-04-01','2026-05-15',7,104),
(503,'Luxor Faces','2026-06-01','2026-07-15',8,NULL);
INSERT INTO [event] VALUES
(1001,20,'LOAN',2026,2026,9,'Touring loan'),
(1002,20,'LOAN',2026,2026,9,'Research loan with no exhibition');
INSERT INTO loan (event_id, lender_id, borrower_id, insurance_value) VALUES
(1001,201,104,50000),(1002,201,104,50000);
INSERT INTO loan_exhibition VALUES (1001,501),(1001,502),(1001,503);
