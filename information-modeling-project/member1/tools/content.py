"""Member 1's solution-document content, kept in one place.

build_pdfs.py puts it into the guide (Member1_Guide.pdf) and build_docx.py into
Member1_Solution_Sections.docx, so the two can never disagree.
Wording follows the team doc "Museum Provenance — شرح المشروع وخطة التيم" and the team plan.
"""

PROBLEM = [
    "A museum looks after about 80,000 objects and wants to know, for each one, who owned it and when. "
    "The difficulty is that this history is incomplete and uncertain. A typical object was owned by a family "
    "until “about 1920”, sold in 1935 or 1937 (two documents disagree), confiscated, restored three times, "
    "lent to six exhibitions, and broken into pieces, some of which are now in other museums.",

    "Curators write down what they find in their own words — “probably”, “c. 1920”, "
    "“1935–1937” — and they cite archives, sale catalogues, letters and inventories that "
    "contradict each other. Today this knowledge lives on paper cards and in the heads of a few experts, so it is "
    "hard to search and easy to lose.",

    "The museum needs a database that answers ownership questions — which objects have an unexplained gap in "
    "their ownership between 1933 and 1945, which objects have parts held by different institutions, and which "
    "sources disagree about who owned an object — without pretending to know more than it does. So the "
    "database must keep every statement together with its source and how sure the source is, store dates as ranges "
    "instead of invented exact days, and keep the museum’s own reconstruction of the history apart from the "
    "evidence behind it, so that a user can always see both what is believed and why.",
]

KEY_IDEA = (
    "We separate what the sources say from what the museum concludes. Every statement made by a source is stored "
    "as a CLAIM, with its confidence and the source’s original wording. The museum’s current best "
    "reconstruction is stored separately as OWNERSHIP_PERIODs, and each period is linked to the claims that "
    "support or contradict it (PERIOD_EVIDENCE). This lets the database hold contradicting and uncertain "
    "information side by side, and lets queries find the contradictions instead of hiding them."
)

# (question, assumption, effect on the model, presented on the slide?)
QUESTIONS = [
    ("Can one object be owned by two owners at the same time?",
     "No. One owner per period; co-owners such as heirs are recorded as one FAMILY party.",
     "OWNERSHIP_PERIOD has exactly one owner (relationship #7).", False),
    ("How precise are the dates: days, months or years?",
     "Mostly years, and often only a range. Every start and end is stored as a range of years (from–to).",
     "start_from / start_to / end_from / end_to on CLAIM and OWNERSHIP_PERIOD.", True),
    ("Is a fragment an object in its own right, with its own number and its own history?",
     "Yes. A fragment is an object that has a parent object and its own holder.",
     "Recursive relationship OBJECT is part of OBJECT (#8).", False),
    ("Can a fragment be split again into smaller fragments?",
     "Yes, rarely. The model allows any number of levels.",
     "The parent of a part can itself have a parent; Q2 uses a recursive query.", False),
    ("Who can be an owner: people, families, dealers, states, museums?",
     "All of these.",
     "PARTY supertype with PERSON and INSTITUTION subtypes and a FAMILY party type.", False),
    ("How do curators express confidence: free text or a fixed scale?",
     "A fixed scale (CERTAIN, PROBABLE, POSSIBLE, DOUBTFUL) plus the original wording.",
     "CLAIM.confidence with a CHECK on the four values; CLAIM.wording keeps the curator's words.", False),
    ("When sources disagree, does the museum keep one official version?",
     "Yes, a current best reconstruction — but every claim stays stored with its source.",
     "CLAIM and OWNERSHIP_PERIOD are separate entities, linked by PERIOD_EVIDENCE (#5).", True),
    ("Does a loan change ownership?",
     "No. A loan happens inside an ownership period.",
     "A LOAN never starts or ends an OWNERSHIP_PERIOD.", False),
    ("Can one loan cover several exhibitions (a touring show)?",
     "Yes.",
     "LOAN — EXHIBITION is many-to-many (#17), the LOAN_EXHIBITION link table.", True),
    ("Can several conservators work on one restoration? Can a studio be a conservator?",
     "Yes to both.",
     "RESTORATION — CONSERVATOR is many-to-many (#18); a conservator is a PARTY (person or institution).", False),
    ("Do we need where an object was physically kept, or only who owned it?",
     "Both: the current location, and the place of each event.",
     "LOCATION entity with #10 (kept at) and #20 (takes place at).", False),
    ("Does the museum record sale prices and insurance values?",
     "Optional; often unknown.",
     "Nullable price_amount / currency (ACQUISITION) and insurance_value (LOAN).", False),
    ("Do you need the history of who held each fragment, or only who holds it now?",
     "Only the current holder for now.",
     "One holder per OBJECT (#9). A known limit, and a ready answer if the instructor asks for holder history.", False),
    ("Is reliability a property of the source or of each statement?",
     "Both: a source has an overall reliability (HIGH / MEDIUM / LOW); each claim has its own confidence.",
     "SOURCE.reliability and CLAIM.confidence are separate attributes (used by Q9).", False),
    ("What if a source says when ownership ended but not when it started?",
     "That is normal. An unknown start or end is left empty, never guessed.",
     "Year columns are nullable; Q1 treats an unknown start as “no coverage before”.", False),
    ("Should the database record which curator entered a claim, and when?",
     "Not needed now; it can be added later.",
     "Not modelled. It is surprise-change drill 3 (new CURATOR role).", False),
]

# (story phrase, hidden problem, how the model handles it, proved by)
CASES = [
    ("“owned by a family until about 1920”", "The end date is not exact (could be 1918 or 1922).",
     "End stored as a range: end_from = 1915, end_to = 1925.", "Q1, Q4"),
    ("“owned by a family”", "The owner is neither one person nor an institution.",
     "PARTY with party_type = FAMILY (the Weber family).", "Q4"),
    ("“sold in 1935 or 1937”", "Two sources give two different dates for one sale.",
     "Each source makes its own CLAIM; both are stored, neither is deleted.", "Q10, Q3"),
    ("“confiscated”", "Ownership changed without a sale.",
     "ACQUISITION.method = CONFISCATION (also PURCHASE, GIFT, RESTITUTION…).", "Q6"),
    ("“restored three times”", "The same event type repeats; one restoration can have several conservators.",
     "RESTORATION subtype of EVENT; M:N with CONSERVATOR.", "Q8"),
    ("“loaned to six exhibitions”", "Loans do not change the owner; one loan can tour.",
     "LOAN event never starts or ends a period; LOAN — EXHIBITION is M:N.", "Q7"),
    ("“fragments of the same object in other museums”", "One object is split across several holders.",
     "Recursive OBJECT is part of OBJECT; every part has its own holder.", "Q2"),
    ("a fragment of a fragment", "Parts can be split again (more than one level).",
     "The recursion works at any depth (the rim chip CMC-1001-F1a).", "Q2"),
    ("a fragment whose whereabouts are unknown", "No holder and no accession number.",
     "holder and accession_no are optional; Q2 does not count an unknown holder as an institution.", "Q2"),
    ("“Curators write ‘probably’”", "Uncertainty is information, not noise.",
     "Fixed confidence scale + original wording on every claim.", "Q5, Q9"),
    ("“cite sources that disagree with each other”", "Contradictions must be stored, not prevented.",
     "One CLAIM per source statement; PERIOD_EVIDENCE.stance = SUPPORTS / CONTRADICTS.", "Q3, Q9"),
    ("“without pretending to know more than it does”", "Evidence and conclusion must not be mixed.",
     "CLAIM (what sources say) is separate from OWNERSHIP_PERIOD (what the museum concludes).", "Q4, Q5"),
    ("“ownership gap … between 1933 and 1945”", "The unknown years are not written anywhere.",
     "Gaps are not stored; Q1 derives them from the periods.", "Q1"),
    ("two periods that overlap", "An overlap must not be reported as a gap.",
     "Q1 uses a running maximum of the end year (gold pendant must NOT appear).", "Q1"),
    ("A owned “until 1936”, B “from 1936”", "A same-year handover is not a contradiction.",
     "Q3 compares cores with a strict < (ceramic plate must NOT appear).", "Q3"),
    ("a purchase from an unknown seller", "The “from” party is unknown.",
     "transfers from (#15b) is optional: from_party can be empty.", "Q4"),
    ("an object still owned by a private person today", "The last period has no end.",
     "is_ongoing = TRUE and no end years (the drawing, Anna Weber since 1946).", "Q1, Q4"),
    ("an object with no recorded history at all", "Zero periods is itself a gap.",
     "Q1 reports objects with no periods as a 12-year gap (the bronze helmet).", "Q1"),
]

# (entity, what makes something an instance, what makes one instance different, main attributes)
ENTITIES = [
    ("OBJECT", "A physical item the museum tracks: a whole object, or a fragment of one, wherever it is now.",
     "object_id (the accession number when one exists; unique but optional).", "title, object_type, accession_no"),
    ("PARTY", "Anyone who can own, lend, borrow, hold or treat an object: a person, a family or an institution.",
     "party_id (names are not unique: two people can be called “L. Kaufmann”).", "name, party_type (PERSON / INSTITUTION / FAMILY)"),
    ("PERSON ⊆ PARTY", "A single human being.", "party_id, shared with PARTY.", "birth_year, death_year"),
    ("INSTITUTION ⊆ PARTY", "An organisation: museum, dealer, auction house, state, library, studio.",
     "party_id, shared with PARTY.", "institution_type"),
    ("CONSERVATOR ⊆ PARTY", "A person or studio that carries out restoration work (a role; overlaps PERSON and INSTITUTION).",
     "party_id, shared with PARTY.", "specialty"),
    ("LOCATION", "A named place at any level — country, city, site, room — that may lie within a larger place.",
     "location_id.", "name, location_type"),
    ("SOURCE", "A document or testimony that says something about an object’s history: archive record, catalogue, letter, inventory, interview.",
     "source_id (titles are not unique).", "title, source_type, author, pub_year, reference, reliability"),
    ("CLAIM", "One statement made by one source about one object: who owned it during a stretch of time, or when an event happened.",
     "claim_id (one source can make several claims about the same object).", "claim_type, year ranges, confidence, wording, page_ref"),
    ("OWNERSHIP_PERIOD", "The museum’s current best reconstruction of one stretch of time during which one party owned one object.",
     "period_id.", "year ranges, is_ongoing, certainty"),
    ("EVENT", "Something that happened to an object at a time: an acquisition, a loan or a restoration.",
     "event_id.", "event_type, year_from – year_to, notes"),
    ("ACQUISITION ⊆ EVENT", "An event in which ownership moved from one party to another: purchase, gift, confiscation, restitution, inheritance.",
     "event_id, shared with EVENT.", "method, price_amount, currency"),
    ("LOAN ⊆ EVENT", "An event in which an object was lent for a time without changing its owner.",
     "event_id, shared with EVENT.", "insurance_value"),
    ("RESTORATION ⊆ EVENT", "An event in which the object was physically treated.",
     "event_id, shared with EVENT.", "treatment, condition_before, condition_after"),
    ("EXHIBITION", "A public show at one venue during a set period.", "exhibition_id.", "title, start_date, end_date"),
]

ASSOCIATIVE = [
    ("PERIOD_EVIDENCE", "One claim used as evidence for one ownership period (from M:N #5).", "(period_id, claim_id)", "stance (SUPPORTS / CONTRADICTS)"),
    ("LOAN_EXHIBITION", "One loan shown at one exhibition (from M:N #17).", "(loan_event_id, exhibition_id)", "—"),
    ("RESTORATION_CONSERVATOR", "One conservator working on one restoration (from M:N #18).", "(event_id, conservator_id)", "role"),
]

# (#, relationship, sentence 1, sentence 2, type, owner of the sentence)
RELATIONSHIPS = [
    ("1", "SOURCE makes CLAIM", "Each source may make one or more claims.", "Each claim must be made by exactly one source.", "1:N", "M4"),
    ("2", "CLAIM is about OBJECT", "Each claim must be about exactly one object.", "Each object may be the subject of one or more claims.", "N:1", "M4"),
    ("3", "CLAIM names PARTY as owner", "Each claim may name exactly one party as the owner.", "Each party may be named as owner in one or more claims.", "N:1", "M4"),
    ("4", "CLAIM dates EVENT", "Each claim may give the date of exactly one event.", "Each event may be dated by one or more claims.", "N:1", "M4"),
    ("5", "CLAIM is evidence for OWNERSHIP_PERIOD", "Each claim may support or contradict one or more ownership periods.", "Each ownership period may be supported or contradicted by one or more claims.", "M:N → PERIOD_EVIDENCE", "M4"),
    ("6", "OBJECT has OWNERSHIP_PERIOD", "Each object may have one or more ownership periods.", "Each ownership period must belong to exactly one object.", "1:N", "M3"),
    ("7", "PARTY owns in OWNERSHIP_PERIOD", "Each party may be the owner in one or more ownership periods.", "Each ownership period must have exactly one owner.", "1:N", "M3"),
    ("8", "OBJECT is part of OBJECT", "Each object may be part of exactly one parent object.", "Each object may have one or more parts.", "1:N recursive", "M2"),
    ("9", "INSTITUTION holds OBJECT", "Each object may be held by exactly one institution (may: whereabouts can be unknown).", "Each institution may hold one or more objects.", "1:N", "M2"),
    ("10", "OBJECT is kept at LOCATION", "Each object may be kept at exactly one location.", "Each location may hold one or more objects.", "N:1", "M2"),
    ("11", "LOCATION lies within LOCATION", "Each location may lie within exactly one parent location.", "Each location may contain one or more locations.", "1:N recursive", "M2"),
    ("12", "OBJECT undergoes EVENT", "Each event must concern exactly one object.", "Each object may undergo one or more events.", "1:N", "M3"),
    ("13", "EVENT starts OWNERSHIP_PERIOD", "Each ownership period may be started by exactly one event.", "Each event may start at most one ownership period.", "1:1 optional", "M3"),
    ("14", "EVENT ends OWNERSHIP_PERIOD", "Each ownership period may be ended by exactly one event.", "Each event may end at most one ownership period.", "1:1 optional", "M3"),
    ("15a", "ACQUISITION transfers to PARTY", "Each acquisition must transfer the object to exactly one party.", "Each party may receive objects in one or more acquisitions.", "N:1", "M3"),
    ("15b", "ACQUISITION transfers from PARTY", "Each acquisition may take the object from exactly one party.", "Each party may give up objects in one or more acquisitions.", "N:1", "M3"),
    ("16a", "LOAN is lent by PARTY", "Each loan must have exactly one lender party.", "Each party may lend in one or more loans.", "N:1", "M2"),
    ("16b", "LOAN is borrowed by INSTITUTION", "Each loan must have exactly one borrower institution.", "Each institution may borrow in one or more loans.", "N:1", "M2"),
    ("17", "LOAN is shown at EXHIBITION", "Each loan may be shown at one or more exhibitions.", "Each exhibition may show objects from one or more loans.", "M:N → LOAN_EXHIBITION", "M2"),
    ("18", "CONSERVATOR carries out RESTORATION", "Each restoration may be carried out by one or more conservators.", "Each conservator may carry out one or more restorations.", "M:N → RESTORATION_CONSERVATOR", "M3"),
    ("19", "EXHIBITION is held at LOCATION", "Each exhibition must be held at exactly one venue.", "Each location may host one or more exhibitions.", "N:1", "M2"),
    ("20", "EVENT takes place at LOCATION", "Each event may take place at exactly one location.", "Each location may be the place of one or more events.", "N:1", "M3"),
    ("21", "INSTITUTION is based at LOCATION", "Each institution may be based at exactly one location.", "Each location may be the base of one or more institutions.", "N:1", "M2"),
    ("22", "INSTITUTION organises EXHIBITION", "Each exhibition may be organised by exactly one institution.", "Each institution may organise one or more exhibitions.", "N:1", "M1 (added)"),
]

# (#, decision, rejected alternative, why)
DECISIONS = [
    ("1", "Store what sources say (CLAIM) separately from the museum’s reconstruction (OWNERSHIP_PERIOD), linked by PERIOD_EVIDENCE.",
     "One owner column per period, or owner columns on OBJECT.",
     "It forces the museum to pick one version and delete the others — exactly “pretending to know more than it does”. Contradictions could not be stored or queried (Q3, Q9)."),
    ("2", "Every start and end is a range of years (from–to).", "One exact DATE column.",
     "“About 1920” and “1935 or 1937” cannot be stored as one date without inventing precision. Ranges let Q1 count only the gaps we are sure of."),
    ("3", "Years as integers, not DATE.", "DATE with a precision flag.",
     "Almost every provenance date is year-level, and integers make range arithmetic simple. Exhibitions keep real DATE columns because their dates are exact."),
    ("4", "PARTY supertype with PERSON and INSTITUTION subtypes and a FAMILY type.", "Separate OWNER, LENDER, BORROWER and CONSERVATOR tables.",
     "The same museum is owner, lender, borrower and holder. “Owner” is a role in a relationship, not a kind of thing; separate tables would duplicate the museum and break joins."),
    ("5", "Fragments are rows of OBJECT with a recursive part-of relationship.", "A separate FRAGMENT table.",
     "Fragments have the same attributes as objects (number, holder, history) and can be split again. One recursive relationship handles any depth."),
    ("6", "EVENT supertype with disjoint ACQUISITION, LOAN and RESTORATION subtypes.", "One wide EVENT table with every column, or three unrelated tables.",
     "One wide table is full of NULLs (a price on a restoration). Three unrelated tables could not share the links to periods, claims and locations."),
    ("7", "Confidence as a fixed 4-level scale plus the original wording.", "Free text only, or a percentage.",
     "Free text cannot be filtered (Q5). A percentage pretends to be precise; curators think in “probably” and “possibly”."),
    ("8", "LOAN — EXHIBITION is many-to-many.", "An exhibition_id column on LOAN.",
     "One touring loan goes to several venues. We found this while normalising the exhibition sheet: the insurance value repeated for every venue of the same loan."),
    ("9", "LOCATION is a hierarchy (room ⊂ site ⊂ city ⊂ country).", "city and country columns on each table.",
     "city → country would be a transitive dependency (not 3NF); one recursive LOCATION removes it."),
    ("10", "Surrogate identifiers (party_id, source_id, claim_id).", "Natural keys such as names or titles.",
     "Names and titles are not unique, and one source can make two claims about the same owner and object."),
    ("11", "The ownership gap is not stored; it is calculated (Q1).", "A gap column or GAP table.",
     "A gap is derived data: it would become wrong as soon as a period is added or corrected."),
]

LIMITS = [
    "SQL alone does not force every EVENT of type LOAN to have a row in LOAN (that needs a trigger or a transaction). The composite foreign key does guarantee the other direction: a LOAN row can only point at an event whose type is LOAN.",
    "No constraint stops two ownership periods of the same object from overlapping. This is deliberate: the museum sometimes does not know which one is right, and Q1 is written to cope with overlaps.",
    "holder shows only the current holder of a fragment, not who held it in the past (client question 13).",
    "Confidence is a fixed four-level scale; finer distinctions stay in the original wording.",
]

EXTRAS = [
    "A recursive part tree of any depth (fragment of a fragment) with a recursive query (Q2).",
    "A hierarchical LOCATION (room ⊂ site ⊂ city ⊂ country).",
    "Seven queries beyond the three required (Q4–Q10).",
    "Composite foreign keys that make a subtype row match its supertype’s type.",
    "A constraint-test file with 8 statements that must fail, and their saved error output.",
    "The E-R diagram in both Crow’s Foot and Chen notation, plus a Mermaid version.",
]

CITATION = [
    "We used an AI assistant (Claude, by Anthropic) while planning: to suggest client questions, a first entity list, "
    "the layout of the E-R diagram and SQL patterns such as recursive CTEs and window functions. We checked every "
    "suggestion against the project brief, rewrote every definition, sentence and explanation in our own words, and "
    "tested every query on our own sample data. Each member can explain every part of the model.",
    "The E-R diagram was drawn in draw.io (diagrams.net). The notation follows the course lectures on E-R modelling "
    "and normalization. [Add any book, website or classmate you used here, with the page or link.]",
]

# (query, the question, expected result on the starter data, must NOT appear)
QUERY_REVIEW = [
    ("Q1", "Objects with an ownership gap of more than 5 years between 1933 and 1945",
     "4 rows: CMC-1006 Bronze helmet 1933–1945 (12) · CMC-1009 Ink drawing of a harbour 1933–1945 (12) · CMC-1002 Carved ivory panel 1938–1945 (7) · CMC-1001 Bronze vase 1939–1945 (6)",
     "CMC-1008 Gold pendant (overlapping periods) · CMC-1003 Marble head (continuous history)"),
    ("Q2", "Objects whose parts are held by different institutions",
     "2 rows: CMC-1001 Bronze vase (4 parts, 3 institutions) · CMC-1004 Painted wooden chest (2 parts, 2 institutions)",
     "CMC-1005 Silver bowl (all parts in one place); the base sherd with an unknown holder is not counted"),
    ("Q3", "Pairs of claims that contradict each other about the owner in the same period",
     "5 pairs: three on the vase (Kaufmann–Becker ×2, German Reich–Becker), one on the ivory panel (Kaufmann–Becker), one on the pendant (Kaufmann–German Reich)",
     "CMC-1007 ceramic plate (same-year handover in 1936)"),
    ("Q4", "Full provenance of the vase with supporting and contradicting claims",
     "6 periods, oldest first, from the Weber family to our museum", "—"),
    ("Q5", "Periods with no CERTAIN or PROBABLE supporting claim", "7 periods, including Galerie Hartmann for the vase", "periods backed by a CERTAIN or PROBABLE claim"),
    ("Q6", "Confiscated objects: taken from whom, and who holds them now", "The vase (from Becker) and the pendant (from Kaufmann)", "objects only bought or given"),
    ("Q7", "Number of loans and exhibitions per object", "Vase: 4 loans, 6 exhibitions (the 2018 touring loan counts once per venue)", "—"),
    ("Q8", "Objects restored more than once, and how many conservators", "Vase: 3 restorations, 2 conservators", "objects restored once"),
    ("Q9", "Claims that contradict an accepted period, with the source’s reliability", "3 claims", "supporting claims"),
    ("Q10", "Two different dates claimed for the same event", "The vase sale: 1935 (Lepke sale catalogue) vs 1937 (Kaufmann letter)", "events with one date"),
]
