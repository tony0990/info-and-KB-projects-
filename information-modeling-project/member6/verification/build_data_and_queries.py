#!/usr/bin/env python3
"""Generate the Member 6 sample-data and query files (SQL Server T-SQL).

One canonical dataset (below) is rendered as SQL Server T-SQL and as
PostgreSQL, so the two demo folders hold identical data. The story is the
team's Bronze-vase story (Members 3/4) merged with Member 2's awkward
cases (fragments at different institutions, a touring loan, a
never-loaned object). Run: python3 build_data_and_queries.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- data ----
# Each entry: table -> (columns, rows). None = NULL. True/False only in
# ownership_period.is_ongoing (rendered 1/0 for T-SQL, TRUE/FALSE for PG).
DATA = {}

DATA["location"] = (["location_id", "name", "location_type", "parent_location_id"], [
    (1, "Egypt", "COUNTRY", None), (2, "Cairo", "CITY", 1),
    (3, "City Museum site", "SITE", 2), (4, "Main building", "BUILDING", 3),
    (5, "Gallery 4", "ROOM", 4), (22, "Gallery 7", "ROOM", 4),
    (19, "Alexandria", "CITY", 1), (20, "Luxor", "CITY", 1),
    (6, "Germany", "COUNTRY", None), (7, "Berlin", "CITY", 6),
    (21, "Neues Museum site", "SITE", 7),
    (8, "Austria", "COUNTRY", None), (9, "Vienna", "CITY", 8),
    (10, "United Kingdom", "COUNTRY", None), (11, "London", "CITY", 10),
    (12, "British Museum site", "SITE", 11),
    (13, "France", "COUNTRY", None), (14, "Paris", "CITY", 13),
    (15, "Louvre site", "SITE", 14),
    (16, "USA", "COUNTRY", None), (17, "New York", "CITY", 16),
    (18, "Metropolitan Museum site", "SITE", 17),
    (24, "Harbour museum site", "SITE", 19),
    (25, "University museum site", "SITE", 2),
])

DATA["party"] = (["party_id", "name", "party_type"], [
    (1, "Weber family", "FAMILY"), (2, "Ludwig Kaufmann", "PERSON"),
    (3, "Hans Becker", "PERSON"), (4, "German Reich", "INSTITUTION"),
    (5, "Galerie Hartmann", "INSTITUTION"), (6, "City Museum", "INSTITUTION"),
    (7, "Anna Weber", "PERSON"), (8, "Conservator A", "PERSON"),
    (9, "Studio B", "INSTITUTION"), (10, "British Museum", "INSTITUTION"),
    (11, "Louvre Museum", "INSTITUTION"),
    (12, "Metropolitan Museum", "INSTITUTION"),
    (13, "Example Family", "FAMILY"), (14, "Conservator C", "PERSON"),
    (15, "Studio D", "INSTITUTION"), (16, "University Museum", "INSTITUTION"),
    (17, "Lepke Auction House", "INSTITUTION"),
    (18, "Weber heirs", "FAMILY"), (19, "H. Weber", "PERSON"),
    (21, "Institution A", "INSTITUTION"), (22, "Institution B", "INSTITUTION"),
    (23, "Institution C", "INSTITUTION"),
])

DATA["person"] = (["party_id", "party_type", "birth_year", "death_year"], [
    (2, "PERSON", 1885, 1951), (3, "PERSON", 1890, 1944),
    (7, "PERSON", 1912, 1998), (8, "PERSON", 1930, 2010),
    (14, "PERSON", 1945, None), (19, "PERSON", 1870, 1925),
])

DATA["institution"] = (["party_id", "party_type", "institution_type", "location_id"], [
    (4, "INSTITUTION", "STATE", 7), (5, "INSTITUTION", "DEALER", 7),
    (6, "INSTITUTION", "MUSEUM", 3), (9, "INSTITUTION", "STUDIO", 2),
    (10, "INSTITUTION", "MUSEUM", 12), (11, "INSTITUTION", "MUSEUM", 15),
    (12, "INSTITUTION", "MUSEUM", 18), (15, "INSTITUTION", "STUDIO", 19),
    (16, "INSTITUTION", "MUSEUM", 25), (17, "INSTITUTION", "AUCTION_HOUSE", 7),
    (21, "INSTITUTION", "MUSEUM", 3), (22, "INSTITUTION", "MUSEUM", 24),
    (23, "INSTITUTION", "MUSEUM", 25),
])

DATA["conservator"] = (["party_id", "specialty"], [
    (8, "metals"), (9, "metals"), (14, "ceramics"), (15, "wood and textiles"),
])

DATA["museum_object"] = (
    ["object_id", "accession_no", "title", "object_type",
     "parent_object_id", "holder_id", "current_location_id"], [
    (1, "CMC-1001", "Bronze vase", "VESSEL", None, 6, 5),
    (2, "CMC-1002", "Carved ivory panel", "IVORY", None, 6, 5),
    (3, "CMC-1003", "Marble head", "SCULPTURE", None, 6, 22),
    (4, "CMC-1004", "Painted wooden chest", "FURNITURE", None, 6, 22),
    (5, "CMC-1005", "Silver bowl", "SILVERWARE", None, 6, 5),
    (6, "CMC-1006", "Bronze helmet", "ARMOUR", None, 6, 22),
    (7, "CMC-1007", "Ceramic plate", "CERAMIC", None, 6, 5),
    (8, "CMC-1008", "Gold pendant", "JEWELLERY", None, 6, 5),
    (9, "CMC-1009", "Ink drawing of a harbour", "WORK_ON_PAPER", None, None, None),
    (10, "CMC-1001-F1", "Vase handle", "FRAGMENT", 1, 6, 5),
    (11, "CMC-1001-F2", "Vase lid", "FRAGMENT", 1, 10, 12),
    (12, "CMC-1001-F3", "Vase base", "FRAGMENT", 1, 11, 15),
    (13, None, "Base sherd, holder unknown", "FRAGMENT", 12, None, None),
    (14, "CMC-1001-F4", "Vase rim", "FRAGMENT", 1, 10, 12),
    (15, "CMC-1004-F1", "Chest lid", "FRAGMENT", 4, 6, 22),
    (16, "CMC-1004-F2", "Chest panel", "FRAGMENT", 4, 12, 18),
    (17, "CMC-1005-F1", "Bowl foot", "FRAGMENT", 5, 6, 5),
    (18, "CMC-1005-F2", "Bowl handle", "FRAGMENT", 5, 6, 5),
    (19, "CMC-1010", "Mask", "MASK", None, 16, 2),
    (20, "CMC-1011", "Never-loaned tablet", "TABLET", None, 6, 22),
    (21, "CMC-1012", "Bronze mirror", "MIRROR", None, 6, 5),
    (22, "CMC-1013", "Stone amphora", "VESSEL", None, 6, 22),
    (23, "CMC-1010-F1", "Mask strap fragment", "FRAGMENT", 19, 16, 2),
    (24, "CMC-1014", "Ivory comb", "IVORY", None, 6, 5),
    # Member 2 awkward-case rows, renumbered (was Statue 1-5, Vase 10-13):
    (30, "STATUE-1", "Statue", "STATUE", None, 21, 5),
    (31, "STATUE-BODY", "Statue body", "FRAGMENT", 30, 21, 5),
    (32, "STATUE-HEAD", "Statue head", "FRAGMENT", 30, 22, 24),
    (33, "STATUE-EYE", "Statue eye", "FRAGMENT", 32, 23, 25),
    (34, None, "Statue arm", "FRAGMENT", 30, None, None),
    (35, "M2-VASE-1", "Member 2 vase", "VESSEL", None, 21, 5),
    (36, "M2-VASE-P1", "Member 2 vase part 1", "FRAGMENT", 35, 21, 5),
    (37, "M2-VASE-P2", "Member 2 vase part 2", "FRAGMENT", 35, 21, 5),
    (38, None, "Member 2 vase part 3", "FRAGMENT", 35, None, None),
])

DATA["source"] = (
    ["source_id", "title", "source_type", "author", "pub_year",
     "reference", "reliability"], [
    (1, "Lepke sale catalogue", "CATALOGUE", "R. Lepke", 1935, "Lot 214", "HIGH"),
    (2, "Kaufmann letter", "LETTER", "L. Kaufmann", 1946, "Family papers", "MEDIUM"),
    (3, "State inventory", "INVENTORY", None, 1938, "File 12", "HIGH"),
    (4, "Weber inventory", "INVENTORY", "H. Weber", 1919, "House list", "MEDIUM"),
    (5, "Anna Weber oral interview", "INTERVIEW", "Anna Weber", 1980, "Tape 3", "LOW"),
    (6, "City Museum accession register", "ARCHIVE", None, 1960, "Register A", "HIGH"),
    (7, "Conservation report 1962", "ARCHIVE", "Conservator A", 1962, "Cons-62", "HIGH"),
    (8, "Bronze Age Europe catalogue", "CATALOGUE", None, 2018, "Exhibition catalogue", "HIGH"),
    (9, "Touring loan agreement 2018", "ARCHIVE", None, 2018, "Loan-18", "HIGH"),
    (10, "British Museum fragment record", "ARCHIVE", None, 2005, "BM-Frag", "HIGH"),
    (11, "Louvre fragment record", "ARCHIVE", None, 2007, "Louvre-Frag", "MEDIUM"),
    (12, "Galerie Hartmann invoice copy", "ARCHIVE", None, 1952, "Invoice H-52", "MEDIUM"),
    (13, "Dealer stock book", "ARCHIVE", None, 1925, "Stock book", "LOW"),
    (14, "University Museum annual report", "BOOK", None, 1975, "Annual report", "MEDIUM"),
    (15, "Restitution file", "ARCHIVE", None, 1946, "Rest-46", "HIGH"),
])

# event: (event_id, object_id, type, year_from, year_to, location_id, notes)
EVENTS = [
    (1, 1, "ACQUISITION", 1938, 1938, 7, "Vase confiscated"),
    (2, 8, "ACQUISITION", 1938, 1938, 7, "Pendant confiscated"),
    (9, 1, "ACQUISITION", 1935, 1937, 9, "Sale of the vase to Kaufmann; year disputed"),
    (30, 1, "ACQUISITION", 1952, 1952, 7, "Vase reaches Galerie Hartmann; seller unknown"),
    (7, 1, "ACQUISITION", 1960, 1960, 2, "City Museum buys the vase"),
    (31, 2, "ACQUISITION", 1946, 1946, 2, "Panel given to City Museum"),
    (32, 7, "ACQUISITION", 1936, 1936, 2, "Plate given to City Museum"),
    (33, 9, "ACQUISITION", 1946, 1946, 9, "Drawing inherited by Anna Weber"),
    (34, 19, "ACQUISITION", 1900, 1900, 2, "Mask inherited by Example Family"),
    (35, 20, "ACQUISITION", 1910, 1910, 2, "Tablet bought by City Museum"),
    (36, 21, "ACQUISITION", 1950, 1950, 2, "Mirror bought by City Museum"),
    (37, 22, "ACQUISITION", 1960, 1960, 2, "Amphora given by Weber heirs"),
    (38, 4, "ACQUISITION", 1910, 1910, 2, "Chest bought by City Museum"),
    (39, 5, "ACQUISITION", 1925, 1925, 2, "Bowl given to City Museum"),
    (40, 3, "ACQUISITION", 1900, 1900, 2, "Marble head bought by City Museum"),
    (8, 1, "LOAN", 1995, 1996, 11, "Vase lent to London"),
    (41, 1, "LOAN", 2001, 2001, 14, "Vase lent to Paris"),
    (42, 1, "LOAN", 2018, 2019, 7, "Touring loan: Berlin, London, Paris"),
    (43, 1, "LOAN", 2022, 2022, 17, "Vase lent to New York"),
    (44, 19, "LOAN", 2026, 2026, 2, "Mask touring loan: Cairo, Alexandria, Luxor"),
    (56, 19, "LOAN", 2026, 2026, 25, "Mask research loan, no exhibition"),
    (45, 2, "LOAN", 2010, 2010, 11, "Panel lent to London"),
    (46, 4, "LOAN", 2015, 2015, 17, "Chest lent to New York"),
    (47, 8, "LOAN", 2020, 2020, 14, "Pendant lent to Paris"),
    (48, 9, "LOAN", 2024, 2024, 11, "Drawing lent by Anna Weber estate"),
    (49, 5, "LOAN", 2019, 2019, 2, "Bowl lent to University Museum"),
    (3, 1, "RESTORATION", 1962, 1962, 2, "First vase restoration"),
    (4, 1, "RESTORATION", 1984, 1984, 2, "Second vase restoration"),
    (5, 1, "RESTORATION", 2009, 2009, 2, "Third vase restoration, two conservators"),
    (6, 3, "RESTORATION", 1990, 1990, 2, "Marble head cleaned"),
    (50, 2, "RESTORATION", 1970, 1970, 2, "Panel consolidated"),
    (51, 4, "RESTORATION", 1980, 1980, 19, "Chest repaint stabilised"),
    (52, 5, "RESTORATION", 1995, 1995, 2, "Bowl polished"),
    (53, 8, "RESTORATION", 2005, 2005, 2, "Pendant clasp repaired"),
    (54, 19, "RESTORATION", 2012, 2012, 19, "Mask strap repaired"),
    (55, 21, "RESTORATION", 2016, 2016, 2, "Mirror surface treated by two conservators"),
]
DATA["event"] = (["event_id", "object_id", "event_type", "year_from",
                  "year_to", "location_id", "notes"], EVENTS)

DATA["acquisition"] = (
    ["event_id", "event_type", "object_id", "method", "to_party_id",
     "from_party_id", "price_amount", "currency"], [
    (1, "ACQUISITION", 1, "CONFISCATION", 4, 3, None, None),
    (2, "ACQUISITION", 8, "CONFISCATION", 4, 2, None, None),
    (9, "ACQUISITION", 1, "PURCHASE", 2, 1, None, None),
    (30, "ACQUISITION", 1, "PURCHASE", 5, None, None, None),
    (7, "ACQUISITION", 1, "PURCHASE", 6, 5, 45000, "EUR"),
    (31, "ACQUISITION", 2, "GIFT", 6, 7, None, None),
    (32, "ACQUISITION", 7, "GIFT", 6, 3, None, None),
    (33, "ACQUISITION", 9, "INHERITANCE", 7, 1, None, None),
    (34, "ACQUISITION", 19, "INHERITANCE", 13, None, None, None),
    (35, "ACQUISITION", 20, "PURCHASE", 6, 17, 1200, "EUR"),
    (36, "ACQUISITION", 21, "PURCHASE", 6, 2, 8000, "EUR"),
    (37, "ACQUISITION", 22, "GIFT", 6, 18, None, None),
    (38, "ACQUISITION", 4, "PURCHASE", 6, 17, 3000, "EUR"),
    (39, "ACQUISITION", 5, "GIFT", 6, 7, None, None),
    (40, "ACQUISITION", 3, "PURCHASE", 6, 17, 5000, "EUR"),
])

DATA["loan"] = (["event_id", "event_type", "lender_id", "borrower_id",
                 "insurance_value"], [
    (8, "LOAN", 6, 10, 200000), (41, "LOAN", 6, 11, 220000),
    (42, "LOAN", 6, 10, 250000), (43, "LOAN", 6, 12, 260000),
    (44, "LOAN", 13, 16, 50000), (56, "LOAN", 13, 16, 50000),
    (45, "LOAN", 6, 10, 80000),
    (46, "LOAN", 6, 12, 90000), (47, "LOAN", 6, 11, 150000),
    (48, "LOAN", 7, 10, 30000), (49, "LOAN", 6, 16, 40000),
])

DATA["restoration"] = (["event_id", "event_type", "treatment",
                        "condition_before", "condition_after"], [
    (3, "RESTORATION", "Corrosion removed", "corroded", "stable"),
    (4, "RESTORATION", "Handle reattached", "handle loose", "stable"),
    (5, "RESTORATION", "Surface cleaned and lacquered", "tarnished", "stable"),
    (6, "RESTORATION", "Surface cleaned", "soiled", "clean"),
    (50, "RESTORATION", "Ivory consolidated", "cracked", "stable"),
    (51, "RESTORATION", "Paint stabilised", "flaking", "stable"),
    (52, "RESTORATION", "Polished", "tarnished", "bright"),
    (53, "RESTORATION", "Clasp repaired", "clasp broken", "working"),
    (54, "RESTORATION", "Strap repaired", "strap torn", "stable"),
    (55, "RESTORATION", "Mirror surface treated", "clouded", "clear"),
])

DATA["exhibition"] = (["exhibition_id", "title", "start_date", "end_date",
                       "venue_location_id", "organiser_id"], [
    (1, "Bronze Age Europe (Berlin)", "2018-03-01", "2018-06-30", 21, 10),
    (2, "Bronze Age Europe (London)", "2018-08-01", "2018-11-30", 12, 10),
    (3, "Bronze Age Europe (Paris)", "2019-01-15", "2019-04-15", 15, 11),
    (4, "Ancient Bronzes", "1995-10-01", "1996-02-01", 12, 10),
    (5, "Treasures of the Mediterranean", "2001-05-01", "2001-09-30", 15, 11),
    (6, "Bronze Masterpieces", "2022-03-01", "2022-07-31", 18, 12),
    (7, "Cairo Faces", "2026-01-10", "2026-03-01", 3, 16),
    (8, "Alexandria Faces", "2026-04-01", "2026-05-15", 19, 16),
    (9, "Luxor Faces", "2026-06-01", "2026-07-15", 20, 16),
    (10, "Ivory and Gold", "2010-02-01", "2010-06-30", 12, 10),
    (11, "Gold of Antiquity", "2020-03-01", "2020-08-31", 15, 11),
    (12, "Painted Wood", "2015-04-01", "2015-09-30", 18, 12),
    (13, "Silver Vessels", "2019-05-01", "2019-10-31", 3, 16),
    (14, "Harbour Drawings", "2024-02-01", "2024-06-30", 12, 10),
    (15, "City Museum Highlights", "2025-01-15", "2025-12-31", 3, 6),
])

DATA["ownership_period"] = (
    ["period_id", "object_id", "owner_id", "start_from", "start_to",
     "end_from", "end_to", "is_ongoing", "certainty",
     "start_event_id", "end_event_id"], [
    (1, 1, 1, None, None, 1915, 1925, False, "PROBABLE", None, None),
    (2, 1, 2, 1935, 1937, 1937, 1937, False, "POSSIBLE", 9, None),
    (3, 1, 3, 1937, 1937, 1938, 1938, False, "PROBABLE", None, 1),
    (4, 1, 4, 1938, 1938, 1939, 1939, False, "CERTAIN", 1, None),
    (5, 1, 5, 1952, 1952, 1960, 1960, False, "DOUBTFUL", 30, 7),
    (6, 1, 6, 1960, 1960, None, None, True, "CERTAIN", 7, None),
    (7, 2, 2, 1920, 1920, 1938, 1938, False, "PROBABLE", None, None),
    (8, 2, 6, 1946, 1946, None, None, True, "CERTAIN", 31, None),
    (9, 3, 6, 1900, 1900, None, None, True, "CERTAIN", 40, None),
    (10, 4, 6, 1910, 1910, None, None, True, "CERTAIN", 38, None),
    (11, 5, 6, 1925, 1925, None, None, True, "CERTAIN", 39, None),
    (12, 7, 3, 1930, 1930, 1936, 1936, False, "PROBABLE", None, 32),
    (13, 7, 6, 1936, 1936, None, None, True, "CERTAIN", 32, None),
    (14, 8, 2, 1925, 1925, 1940, 1940, False, "PROBABLE", None, 2),
    (15, 8, 4, 1938, 1938, 1946, 1946, False, "CERTAIN", 2, None),
    (16, 8, 6, 1946, 1946, None, None, True, "CERTAIN", None, None),
    (17, 9, 7, 1946, 1946, None, None, True, "PROBABLE", 33, None),
    (18, 19, 13, 1900, 1900, None, None, True, "PROBABLE", 34, None),
    (19, 20, 6, 1910, 1910, None, None, True, "CERTAIN", 35, None),
    (20, 21, 2, 1920, 1920, 1950, 1950, False, "PROBABLE", None, 36),
    (21, 21, 6, 1950, 1950, None, None, True, "CERTAIN", 36, None),
    (22, 22, 1, 1900, 1900, 1960, 1960, False, "PROBABLE", None, 37),
    (23, 22, 6, 1960, 1960, None, None, True, "CERTAIN", 37, None),
    (24, 24, 6, 1900, 1900, None, None, True, "CERTAIN", None, None),
    (25, 30, 21, 1900, 1900, None, None, True, "PROBABLE", None, None),
    (26, 35, 21, 1900, 1900, None, None, True, "PROBABLE", None, None),
])

DATA["claim"] = (
    ["claim_id", "source_id", "object_id", "claim_type", "owner_party_id",
     "event_id", "start_from", "start_to", "end_from", "end_to",
     "confidence", "wording", "page_ref"], [
    (1, 1, 1, "OWNERSHIP", 2, None, 1935, 1935, 1938, 1938, "PROBABLE", "Kaufmann collection", "p. 12"),
    (2, 2, 1, "OWNERSHIP", 3, None, 1936, 1936, 1939, 1939, "POSSIBLE", "Becker had it, I believe", "letter 4"),
    (3, 3, 1, "OWNERSHIP", 4, None, 1938, 1938, 1939, 1939, "CERTAIN", "seized 1938", "File 12"),
    (4, 2, 1, "OWNERSHIP", 2, None, 1937, 1937, 1938, 1938, "DOUBTFUL", "mine only from 1937, I think", "letter 4"),
    (5, 1, 2, "OWNERSHIP", 2, None, 1920, 1920, 1938, 1938, "PROBABLE", "Kaufmann panel", "p. 31"),
    (6, 2, 2, "OWNERSHIP", 3, None, 1930, 1930, 1935, 1935, "POSSIBLE", "Becker showed the panel", "letter 7"),
    (7, 2, 8, "OWNERSHIP", 2, None, 1925, 1925, 1940, 1940, "PROBABLE", "my pendant", "letter 2"),
    (8, 3, 8, "OWNERSHIP", 4, None, 1938, 1938, 1946, 1946, "CERTAIN", "pendant seized", "File 12"),
    (9, 1, 7, "OWNERSHIP", 3, None, 1930, 1930, 1936, 1936, "PROBABLE", "Becker plate", "p. 40"),
    (10, 3, 7, "OWNERSHIP", 6, None, 1936, 1936, 1950, 1950, "CERTAIN", "to City Museum 1936", "File 20"),
    (11, 4, 1, "OWNERSHIP", 1, None, None, None, 1915, 1925, "CERTAIN", "family vase, until about 1920", "House list"),
    (12, 5, 2, "OWNERSHIP", 1, None, None, None, 1930, 1930, "DOUBTFUL", "the panel stayed with us", "Tape 3"),
    (13, 5, 1, "OWNERSHIP", 5, None, 1952, 1952, 1960, 1960, "POSSIBLE", "Hartmann had the vase later", "Tape 3"),
    (14, 1, 1, "EVENT", None, 9, 1935, 1935, None, None, "PROBABLE", "sold in 1935", "p. 12"),
    (15, 2, 1, "EVENT", None, 9, 1937, 1937, None, None, "POSSIBLE", "I bought it in 1937", "letter 4"),
    (16, 3, 1, "EVENT", None, 9, 1935, 1937, None, None, "DOUBTFUL", "sold in the mid-1930s", "File 12"),
    (17, 5, 1, "EVENT", None, 3, 1962, 1962, None, None, "POSSIBLE", "repaired in 1962", "Tape 3"),
    (18, 6, 1, "OWNERSHIP", 6, None, 1960, 1960, None, None, "CERTAIN", "accessioned 1960", "Register A"),
    (19, 6, 2, "OWNERSHIP", 6, None, 1946, 1946, None, None, "CERTAIN", "panel accessioned 1946", "Register A"),
    (20, 6, 3, "OWNERSHIP", 6, None, 1900, 1900, None, None, "CERTAIN", "marble head accessioned 1900", "Register A"),
    (21, 13, 4, "OWNERSHIP", 6, None, 1910, 1910, None, None, "PROBABLE", "chest sold to City Museum", "Stock book"),
    (22, 6, 5, "OWNERSHIP", 6, None, 1925, 1925, None, None, "CERTAIN", "bowl accessioned 1925", "Register A"),
    (23, 15, 8, "OWNERSHIP", 6, None, 1946, 1946, None, None, "CERTAIN", "pendant returned to City Museum", "Rest-46"),
    (24, 5, 9, "OWNERSHIP", 7, None, 1946, 1946, None, None, "POSSIBLE", "the drawing came to me", "Tape 3"),
    (25, 14, 19, "OWNERSHIP", 13, None, 1900, 1900, None, None, "PROBABLE", "mask kept by Example Family", "Annual report"),
    (26, 6, 20, "OWNERSHIP", 6, None, 1910, 1910, None, None, "CERTAIN", "tablet accessioned 1910", "Register A"),
    (27, 2, 21, "OWNERSHIP", 2, None, 1920, 1920, 1950, 1950, "PROBABLE", "my bronze mirror", "letter 6"),
    (28, 6, 21, "OWNERSHIP", 6, None, 1950, 1950, None, None, "CERTAIN", "mirror accessioned 1950", "Register A"),
    (29, 4, 22, "OWNERSHIP", 1, None, 1900, 1900, 1960, 1960, "PROBABLE", "stone amphora in the house", "House list"),
    (30, 6, 22, "OWNERSHIP", 6, None, 1960, 1960, None, None, "CERTAIN", "amphora accessioned 1960", "Register A"),
    (31, 9, 1, "EVENT", None, 42, 2018, 2018, None, None, "CERTAIN", "touring loan starts 2018", "Loan-18"),
    (32, 7, 1, "EVENT", None, 3, 1962, 1962, None, None, "CERTAIN", "restored in 1962", "Cons-62"),
    (33, 10, 11, "OWNERSHIP", 10, None, 2005, 2005, None, None, "POSSIBLE", "vase lid held here", "BM-Frag"),
    (34, 11, 12, "OWNERSHIP", 11, None, 2007, 2007, None, None, "POSSIBLE", "vase base held here", "Louvre-Frag"),
    (35, 12, 1, "OWNERSHIP", 5, None, 1952, 1952, 1960, 1960, "POSSIBLE", "Hartmann invoice copy", "Invoice H-52"),
    (36, 6, 24, "OWNERSHIP", 6, None, 1900, 1900, None, None, "CERTAIN", "ivory comb accessioned 1900", "Register A"),
    (37, 14, 30, "OWNERSHIP", 21, None, 1900, 1900, None, None, "PROBABLE", "statue kept by Institution A", "Annual report"),
    (38, 14, 35, "OWNERSHIP", 21, None, 1900, 1900, None, None, "PROBABLE", "vase kept by Institution A", "Annual report"),
])

DATA["period_evidence"] = (["period_id", "claim_id", "stance"], [
    (2, 1, "SUPPORTS"), (2, 2, "CONTRADICTS"), (3, 2, "SUPPORTS"),
    (4, 3, "SUPPORTS"), (1, 11, "SUPPORTS"), (5, 13, "SUPPORTS"),
    (7, 5, "SUPPORTS"), (7, 12, "CONTRADICTS"), (12, 9, "SUPPORTS"),
    (13, 10, "SUPPORTS"), (14, 7, "SUPPORTS"), (15, 8, "SUPPORTS"),
    (6, 18, "SUPPORTS"), (8, 19, "SUPPORTS"), (9, 20, "SUPPORTS"),
    (10, 21, "SUPPORTS"), (11, 22, "SUPPORTS"), (16, 23, "SUPPORTS"),
    (17, 24, "SUPPORTS"), (18, 25, "SUPPORTS"), (19, 26, "SUPPORTS"),
    (20, 27, "SUPPORTS"), (21, 28, "SUPPORTS"), (22, 29, "SUPPORTS"),
    (23, 30, "SUPPORTS"), (5, 35, "SUPPORTS"), (24, 36, "SUPPORTS"),
    (25, 37, "SUPPORTS"), (26, 38, "SUPPORTS"),
])

DATA["loan_exhibition"] = (["loan_event_id", "exhibition_id"], [
    (8, 4), (41, 5), (42, 1), (42, 2), (42, 3), (43, 6),
    (44, 7), (44, 8), (44, 9), (45, 10), (46, 12), (47, 11),
    (48, 14), (49, 13),
])

DATA["restoration_conservator"] = (["event_id", "conservator_id", "role"], [
    (3, 8, "lead"), (4, 9, "lead"), (5, 8, "lead"), (5, 9, "assistant"),
    (6, 8, "lead"), (50, 14, "lead"), (51, 15, "lead"), (52, 14, "lead"),
    (53, 8, "lead"), (54, 15, "lead"), (55, 14, "lead"), (55, 15, "assistant"),
])

ORDER = ["location", "party", "person", "institution", "conservator",
         "museum_object", "source", "event", "acquisition", "loan",
         "restoration", "exhibition", "ownership_period", "claim",
         "period_evidence", "loan_exhibition", "restoration_conservator"]

HEADER = """/*
  Museum Provenance - Member 6 integrated sample data (02_sample_data.sql)
  Dialect: {dialect}. Same rows in both demo folders; only literal syntax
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
"""


def literal(value, dialect):
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return ("1" if value else "0") if dialect == "sqlserver" \
            else ("TRUE" if value else "FALSE")
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def table_name(table, dialect):
    if dialect == "sqlserver":
        return f"dbo.[{table}]" if table in ("event", "source") else f"dbo.{table}"
    return table


def render_data(dialect):
    out = [HEADER.format(dialect="SQL Server T-SQL" if dialect == "sqlserver"
                          else "PostgreSQL")]
    if dialect == "sqlserver":
        out.append("SET NOCOUNT ON;\nBEGIN TRANSACTION;\n")
    else:
        out.append("BEGIN;\n")
    for table in ORDER:
        cols, rows = DATA[table]
        out.append(f"-- {table}: {len(rows)} rows")
        values = ",\n    ".join(
            "(" + ", ".join(literal(v, dialect) for v in row) + ")"
            for row in rows)
        out.append(f"INSERT INTO {table_name(table, dialect)} "
                   f"({', '.join(cols)}) VALUES\n    {values};\n")
    out.append("COMMIT TRANSACTION;" if dialect == "sqlserver" else "COMMIT;")
    out.append("")
    return "\n".join(out)


# ------------------------------------------------------------- queries ----
# Neutral SQL; render_queries() adapts the few dialect differences:
# dbo. prefix + bracketed [event]/[source] (T-SQL), WITH RECURSIVE (PG
# only), STRING_AGG ordering syntax, is_ongoing comparison, section echo.
QUERIES = r'''
-- =====================================================================
-- Q1  Ownership gaps of more than 5 years, 1933-1945 (REQUIRED, M3-05)
-- Adapted from Member 3 (04_q1_definite_gaps.sql). DEFINITE gaps only:
-- years no recorded period could cover even at its widest. The running
-- MAX stops overlapping periods (gold pendant) creating a false gap.
-- Convention: gap_years = gap_to - gap_from, listed when > 5.
-- =====================================================================
{SECTION:Q1}
WITH whole_object AS (
    SELECT object_id, accession_no, title FROM museum_object
    WHERE parent_object_id IS NULL
),
spans AS (
    SELECT object_id, COALESCE(start_from, -9999) AS lo,
           CASE WHEN is_ongoing = {TRUE} THEN 9999
                ELSE COALESCE(end_to, 9999) END AS hi
    FROM ownership_period
    UNION ALL SELECT object_id, 1932, 1932 FROM whole_object
    UNION ALL SELECT object_id, 1946, 1946 FROM whole_object
),
covered AS (
    SELECT object_id, lo,
           MAX(hi) OVER (PARTITION BY object_id ORDER BY lo, hi
                         ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
               AS covered_until
    FROM spans
),
gaps AS (
    SELECT object_id,
           CASE WHEN covered_until > 1933 THEN covered_until ELSE 1933 END
               AS gap_from,
           CASE WHEN lo < 1945 THEN lo ELSE 1945 END AS gap_to,
           (CASE WHEN lo - 1 < 1945 THEN lo - 1 ELSE 1945 END)
             - (CASE WHEN covered_until + 1 > 1933
                     THEN covered_until + 1 ELSE 1933 END) + 1
               AS missing_years
    FROM covered
    WHERE covered_until IS NOT NULL
)
SELECT w.accession_no, w.title, g.gap_from, g.gap_to,
       g.gap_to - g.gap_from AS gap_years, g.missing_years,
       CASE
         WHEN NOT EXISTS (SELECT 1 FROM ownership_period p
                          WHERE p.object_id = g.object_id)
           THEN 'NO_PERIODS'
         WHEN NOT EXISTS (SELECT 1 FROM ownership_period p
                          WHERE p.object_id = g.object_id
                            AND COALESCE(p.end_to, p.end_from, p.start_to)
                                <= g.gap_from)
           THEN 'BEFORE_FIRST'
         WHEN NOT EXISTS (SELECT 1 FROM ownership_period p
                          WHERE p.object_id = g.object_id
                            AND COALESCE(p.start_from, p.start_to, p.end_from)
                                >= g.gap_to)
           THEN 'AFTER_LAST'
         ELSE 'INTERNAL'
       END AS gap_position,
       'DEFINITE' AS gap_status
FROM gaps g
JOIN whole_object w ON w.object_id = g.object_id
WHERE g.gap_to - g.gap_from > 5
ORDER BY gap_years DESC, w.accession_no DESC;

-- =====================================================================
-- Q2  Objects whose parts are held by different institutions
--     (REQUIRED, M2-04; adapted from Member 2 q2.sql)
-- Recursive walk from each root object down through parts of parts.
-- COUNT(DISTINCT holder_id) ignores NULL: an unknown holder is not
-- evidence of a different institution.
-- =====================================================================
{SECTION:Q2}
WITH {RECURSIVE}part_tree AS (
    SELECT root.object_id AS root_id, child.object_id AS part_id,
           child.holder_id
    FROM museum_object root
    JOIN museum_object child ON child.parent_object_id = root.object_id
    WHERE root.parent_object_id IS NULL
    UNION ALL
    SELECT pt.root_id, child.object_id, child.holder_id
    FROM part_tree pt
    JOIN museum_object child ON child.parent_object_id = pt.part_id
)
SELECT root.accession_no, root.title,
       COUNT(*) AS number_of_parts,
       COUNT(DISTINCT pt.holder_id) AS institutions_holding_parts
FROM part_tree pt
JOIN museum_object root ON root.object_id = pt.root_id
GROUP BY root.object_id, root.accession_no, root.title
HAVING COUNT(DISTINCT pt.holder_id) > 1
ORDER BY root.accession_no;

-- =====================================================================
-- Q2b  Detail: every part of each Q2 object, with its holder (M2-04;
--      adapted from Member 2 q2b.sql). LEFT JOIN keeps the part whose
--      holder is unknown.
-- =====================================================================
{SECTION:Q2b}
WITH {RECURSIVE}part_tree AS (
    SELECT root.object_id AS root_id, child.object_id AS part_id,
           child.holder_id
    FROM museum_object root
    JOIN museum_object child ON child.parent_object_id = root.object_id
    WHERE root.parent_object_id IS NULL
    UNION ALL
    SELECT pt.root_id, child.object_id, child.holder_id
    FROM part_tree pt
    JOIN museum_object child ON child.parent_object_id = pt.part_id
),
qualified_roots AS (
    SELECT root_id FROM part_tree
    GROUP BY root_id
    HAVING COUNT(DISTINCT holder_id) > 1
)
SELECT root.accession_no AS root_accession_no, root.title AS root_title,
       part.accession_no AS part_accession_no, part.title AS part_title,
       holder_party.name AS holder_name
FROM part_tree pt
JOIN qualified_roots qr ON qr.root_id = pt.root_id
JOIN museum_object root ON root.object_id = pt.root_id
JOIN museum_object part ON part.object_id = pt.part_id
LEFT JOIN party holder_party ON holder_party.party_id = pt.holder_id
ORDER BY root.accession_no, part.object_id;

-- =====================================================================
-- Q3  Pairs of claims that contradict each other about the owner in
--     the same period (REQUIRED, M4-05; adapted from Member 4
--     03_q3_contradicting_claims.sql). Cores (start_to..end_from) must
--     overlap; strict < keeps a same-year handover (plate, 1936) out.
-- =====================================================================
{SECTION:Q3}
SELECT o.accession_no,
       a.claim_id AS claim_a, pa.name AS owner_a,
       sa.title AS source_a, a.confidence AS confidence_a,
       b.claim_id AS claim_b, pb.name AS owner_b,
       sb.title AS source_b, b.confidence AS confidence_b,
       CASE WHEN COALESCE(a.start_to, a.end_from)
                 > COALESCE(b.start_to, b.end_from)
            THEN COALESCE(a.start_to, a.end_from)
            ELSE COALESCE(b.start_to, b.end_from) END AS overlap_from,
       CASE WHEN COALESCE(a.end_from, a.start_to)
                 < COALESCE(b.end_from, b.start_to)
            THEN COALESCE(a.end_from, a.start_to)
            ELSE COALESCE(b.end_from, b.start_to) END AS overlap_to
FROM claim a
JOIN claim b
  ON b.object_id = a.object_id
 AND a.claim_id < b.claim_id
 AND a.owner_party_id <> b.owner_party_id
 AND COALESCE(a.start_to, a.end_from) < COALESCE(b.end_from, b.start_to)
 AND COALESCE(b.start_to, b.end_from) < COALESCE(a.end_from, a.start_to)
JOIN museum_object o ON o.object_id = a.object_id
JOIN party pa ON pa.party_id = a.owner_party_id
JOIN party pb ON pb.party_id = b.owner_party_id
JOIN source sa ON sa.source_id = a.source_id
JOIN source sb ON sb.source_id = b.source_id
WHERE a.claim_type = 'OWNERSHIP'
  AND b.claim_type = 'OWNERSHIP'
ORDER BY o.accession_no, a.claim_id, b.claim_id;

-- =====================================================================
-- Q4  Full provenance of the Bronze vase, oldest first, with the
--     claims supporting and contradicting each period (M3-06;
--     adapted from Member 3 06_q4_provenance.sql). LEFT JOIN keeps
--     periods that have no evidence rows.
-- =====================================================================
{SECTION:Q4}
SELECT p.period_id, o.name AS owner, p.start_from, p.start_to,
       p.end_from, p.end_to, p.is_ongoing, p.certainty,
       {AGG_SUPPORTS} AS supported_by,
       {AGG_CONTRADICTS} AS contradicted_by
FROM museum_object m
JOIN ownership_period p ON p.object_id = m.object_id
JOIN party o ON o.party_id = p.owner_id
LEFT JOIN period_evidence pe ON pe.period_id = p.period_id
LEFT JOIN claim c ON c.claim_id = pe.claim_id
LEFT JOIN source s ON s.source_id = c.source_id
WHERE m.accession_no = 'CMC-1001'
GROUP BY p.period_id, o.name, p.start_from, p.start_to, p.end_from,
         p.end_to, p.is_ongoing, p.certainty
ORDER BY COALESCE(p.start_from, p.start_to, p.end_from, p.end_to),
         p.period_id;

-- =====================================================================
-- Q5  Weakly documented periods: no CERTAIN or PROBABLE supporting
--     claim (M4-06; adapted from Member 4 04_q5_weakly_documented.sql)
-- =====================================================================
{SECTION:Q5}
SELECT p.period_id, o.accession_no, o.title, owner.name AS owner,
       p.start_from, p.start_to, p.end_from, p.end_to,
       p.is_ongoing, p.certainty
FROM ownership_period p
JOIN museum_object o ON o.object_id = p.object_id
JOIN party owner ON owner.party_id = p.owner_id
WHERE NOT EXISTS (
    SELECT 1
    FROM period_evidence pe
    JOIN claim c ON c.claim_id = pe.claim_id
    WHERE pe.period_id = p.period_id
      AND pe.stance = 'SUPPORTS'
      AND c.confidence IN ('CERTAIN', 'PROBABLE')
)
ORDER BY p.period_id;

-- =====================================================================
-- Q6  Confiscated objects: taken from whom, held by whom now (M3-06;
--     adapted from Member 3 07_q6_confiscated.sql). Holder is custody,
--     not ownership.
-- =====================================================================
{SECTION:Q6}
SELECT m.accession_no, m.title, e.year_from, e.year_to,
       COALESCE(f.name, '(unknown)') AS taken_from,
       t.name AS taken_by,
       COALESCE(h.name, '(unknown)') AS current_holder
FROM acquisition a
JOIN event e ON e.event_id = a.event_id
JOIN museum_object m ON m.object_id = e.object_id
JOIN party t ON t.party_id = a.to_party_id
LEFT JOIN party f ON f.party_id = a.from_party_id
LEFT JOIN party h ON h.party_id = m.holder_id
WHERE a.method = 'CONFISCATION'
ORDER BY m.accession_no, e.year_from;

-- =====================================================================
-- Q7  Loans and distinct exhibitions per object (M2-05; adapted from
--     Member 2 q7.sql). COUNT(DISTINCT ...) because one touring loan
--     joins to several exhibitions; LEFT JOIN keeps never-loaned
--     objects at 0 and 0.
-- =====================================================================
{SECTION:Q7}
SELECT o.accession_no, o.title,
       COUNT(DISTINCT l.event_id) AS loan_count,
       COUNT(DISTINCT le.exhibition_id) AS exhibition_count
FROM museum_object o
LEFT JOIN event e ON e.object_id = o.object_id AND e.event_type = 'LOAN'
LEFT JOIN loan l ON l.event_id = e.event_id
LEFT JOIN loan_exhibition le ON le.loan_event_id = l.event_id
GROUP BY o.object_id, o.accession_no, o.title
ORDER BY o.object_id;

-- =====================================================================
-- Q8  Objects restored more than once, and how many conservators
--     worked on them (M3-06; adapted from Member 3
--     08_q8_restorations.sql). COUNT(DISTINCT event) stops a
--     two-conservator restoration being counted twice.
-- =====================================================================
{SECTION:Q8}
SELECT m.accession_no, m.title,
       COUNT(DISTINCT r.event_id) AS restorations,
       COUNT(DISTINCT rc.conservator_id) AS conservators
FROM restoration r
JOIN event e ON e.event_id = r.event_id
JOIN museum_object m ON m.object_id = e.object_id
LEFT JOIN restoration_conservator rc ON rc.event_id = r.event_id
GROUP BY m.object_id, m.accession_no, m.title
HAVING COUNT(DISTINCT r.event_id) > 1
ORDER BY restorations DESC, m.accession_no;

-- =====================================================================
-- Q9  Claims contradicting accepted periods, with source reliability
--     (M4-06; adapted from Member 4 05_q9_contradicting_accepted.sql).
--     Most reliable sources first: those contradictions matter most.
-- =====================================================================
{SECTION:Q9}
SELECT o.accession_no, p.period_id, accepted.name AS accepted_owner,
       c.claim_id, claimed.name AS claimed_owner, c.confidence,
       s.title AS source_title, s.reliability
FROM period_evidence pe
JOIN ownership_period p ON p.period_id = pe.period_id
JOIN museum_object o ON o.object_id = p.object_id
JOIN party accepted ON accepted.party_id = p.owner_id
JOIN claim c ON c.claim_id = pe.claim_id
LEFT JOIN party claimed ON claimed.party_id = c.owner_party_id
JOIN source s ON s.source_id = c.source_id
WHERE pe.stance = 'CONTRADICTS'
ORDER BY CASE s.reliability
           WHEN 'HIGH' THEN 1
           WHEN 'MEDIUM' THEN 2
           WHEN 'LOW' THEN 3
           ELSE 4
         END,
         o.accession_no, c.claim_id;

-- =====================================================================
-- Q10  Two different dates claimed for the same event (M4-06; adapted
--      from Member 4 06_q10_two_dates_one_event.sql). Disjoint year
--      ranges only: "1935" and "1935-1937" can both be true.
-- =====================================================================
{SECTION:Q10}
SELECT e.event_id, e.event_type, o.accession_no,
       a.claim_id AS claim_a, sa.title AS source_a,
       a.start_from AS year_a_from, a.start_to AS year_a_to,
       a.confidence AS confidence_a,
       b.claim_id AS claim_b, sb.title AS source_b,
       b.start_from AS year_b_from, b.start_to AS year_b_to,
       b.confidence AS confidence_b
FROM claim a
JOIN claim b ON b.event_id = a.event_id AND a.claim_id < b.claim_id
JOIN event e ON e.event_id = a.event_id
JOIN museum_object o ON o.object_id = e.object_id
JOIN source sa ON sa.source_id = a.source_id
JOIN source sb ON sb.source_id = b.source_id
WHERE a.claim_type = 'EVENT'
  AND b.claim_type = 'EVENT'
  AND (a.start_to < b.start_from OR b.start_to < a.start_from)
ORDER BY e.event_id, a.claim_id, b.claim_id;
'''

QUERIES_HEADER = """/*
  Museum Provenance - Member 6 queries Q1-Q10 + Q2b (03_queries.sql)
  Dialect: {dialect}. Identical logic and results in both demo folders.
  Each query is adapted from its owner's file (see the comment above it)
  and retargeted at the integrated schema/data. Run after
  01_schema.sql and 02_sample_data.sql.
*/
"""

TABLES = ["museum_object", "ownership_period", "period_evidence",
          "restoration_conservator", "loan_exhibition", "acquisition",
          "restoration", "exhibition", "claim", "party", "source",
          "event", "loan"]


def render_queries(dialect):
    import re
    sql = QUERIES
    if dialect == "sqlserver":
        sql = sql.replace("{RECURSIVE}", "")
        sql = sql.replace("{TRUE}", "1")
        for stance in ("SUPPORTS", "CONTRADICTS"):
            expr = ("CASE WHEN pe.stance = '%s' THEN "
                    "CONCAT('#', CAST(c.claim_id AS VARCHAR(10)), ' ', "
                    "s.title, ' (', c.confidence, ')') END" % stance)
            sql = sql.replace("{AGG_%s}" % stance,
                              "STRING_AGG(%s, '; ') WITHIN GROUP "
                              "(ORDER BY c.claim_id)" % expr)
        sql = re.sub(r"\{SECTION:(Q\w+)\}",
                     r"PRINT '== \1 ==';", sql)
        for t in TABLES:
            name = f"dbo.[{t}]" if t in ("event", "source") else f"dbo.{t}"
            sql = re.sub(rf"\b(FROM|JOIN)\s+{t}\b", rf"\1 {name}", sql)
    else:
        sql = sql.replace("{RECURSIVE}", "RECURSIVE ")
        sql = sql.replace("{TRUE}", "TRUE")
        for stance in ("SUPPORTS", "CONTRADICTS"):
            expr = ("CASE WHEN pe.stance = '%s' THEN "
                    "'#' || c.claim_id || ' ' || s.title || ' (' || "
                    "c.confidence || ')' END" % stance)
            sql = sql.replace("{AGG_%s}" % stance,
                              "STRING_AGG(%s, '; ' ORDER BY c.claim_id)"
                              % expr)
        sql = re.sub(r"\{SECTION:(Q\w+)\}",
                     r"SELECT '== \1 ==' AS section;", sql)
    header = QUERIES_HEADER.format(
        dialect="SQL Server T-SQL" if dialect == "sqlserver"
        else "PostgreSQL")
    return header + sql


if __name__ == "__main__":
    # SQL Server is the team's common DBMS: only the T-SQL files are written.
    # (render_*("postgresql") still works if a PostgreSQL copy is ever needed.)
    set_header = "SET ANSI_NULLS ON;\nSET QUOTED_IDENTIFIER ON;\nGO\n\n"
    for dialect in ("sqlserver",):
        for filename, text in (
                ("02_sample_data.sql", render_data(dialect)),
                ("03_queries.sql", render_queries(dialect))):
            end = text.index("*/") + 2
            text = text[:end] + "\n\n" + set_header + text[end:].lstrip("\n")
            path = ROOT / dialect / filename
            path.write_text(text, encoding="utf-8", newline="\n")
            print(path, "written")
    for table in ORDER:
        print(table, len(DATA[table][1]))

