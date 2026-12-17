"""Single source of Member 4's text: used by the technical documentation
(PDF) and the solution sections (Word), so they cannot drift."""

SCOPE = ("Member 4 covers SOURCE, CLAIM, the confidence scale, PERIOD_EVIDENCE and "
         "uncertain dates, relationships #1-#5, and queries Q3, Q5, Q9 and Q10 "
         "(tasks M4-01 to M4-07).")

TASKS = [
    ("M4-01", "Define SOURCE (type, author, year, reference, reliability) and CLAIM "
              "(one statement by one source about one object).", "Sections 2, 3"),
    ("M4-02", "Define PERIOD_EVIDENCE and explain why claims and periods are separate.",
     "Section 4"),
    ("M4-03", "Own the uncertainty design: 4-level confidence, year ranges, claim core.",
     "Section 5"),
    ("M4-04", "Two-sentence relationships #1-#5.", "Section 6"),
    ("M4-05", "Write Q3 and explain it line by line.", "Section 9.1"),
    ("M4-06", "Write Q5, Q9, Q10.", "Sections 9.2-9.4"),
    ("M4-07", "Present sources, claims, confidence, evidence (1.5 min), 1935-or-1937 example.",
     "Slides"),
]

ENTITIES = [
    ("SOURCE",
     "A document or testimony that says something about an object's history: archive "
     "record, catalogue, letter, inventory, interview or book.",
     "source_id (titles are not unique)",
     "title, source_type, author, pub_year, reference, reliability (HIGH/MEDIUM/LOW)"),
    ("CLAIM",
     "One statement made by one source about one object: who owned it during a "
     "stretch of time (OWNERSHIP), or when an event happened (EVENT).",
     "claim_id (one source can make several claims about the same object)",
     "claim_type, owner_party_id (optional), event_id (optional), start_from/start_to, "
     "end_from/end_to, confidence, wording, page_ref"),
    ("PERIOD_EVIDENCE",
     "One claim used as evidence for one ownership period. Associative entity "
     "from the M:N relationship #5.",
     "(period_id, claim_id) composite",
     "stance (SUPPORTS / CONTRADICTS)"),
]

RELATIONSHIPS = [
    ("1", "SOURCE makes CLAIM",
     "Each source may make one or more claims.",
     "Each claim must be made by exactly one source.", "1:N"),
    ("2", "CLAIM is about OBJECT",
     "Each claim must be about exactly one object.",
     "Each object may be the subject of one or more claims.", "N:1"),
    ("3", "CLAIM names PARTY as owner",
     "Each claim may name exactly one party as the owner.",
     "Each party may be named as owner in one or more claims.", "N:1"),
    ("4", "CLAIM dates EVENT",
     "Each claim may give the date of exactly one event.",
     "Each event may be dated by one or more claims.", "N:1"),
    ("5", "CLAIM is evidence for OWNERSHIP_PERIOD",
     "Each claim may support or contradict one or more ownership periods.",
     "Each ownership period may be supported or contradicted by one or more claims.",
     "M:N -> PERIOD_EVIDENCE"),
]

CONFIDENCE = [
    ("CERTAIN", "Documented; no reasonable doubt."),
    ("PROBABLE", "Strong evidence, with minor gaps."),
    ("POSSIBLE", "Plausible, but supported by weak evidence."),
    ("DOUBTFUL", "Recorded, but likely wrong."),
]

DECISIONS = [
    ("Store what sources say (CLAIM) separately from the museum's reconstruction "
     "(OWNERSHIP_PERIOD), linked by PERIOD_EVIDENCE.",
     "One owner column per period, or owner columns on OBJECT.",
     "It forces the museum to pick one version and delete the others, which is exactly "
     "'pretending to know more than it does'. Contradictions could not be stored or queried."),
    ("Confidence as a fixed 4-level scale plus the original wording.",
     "Free text only, or a percentage.",
     "Free text cannot be filtered (Q5 needs CERTAIN/PROBABLE). A percentage pretends to "
     "be precise; curators think in 'probably' and 'possibly', so the wording is kept too."),
    ("Reliability on SOURCE (HIGH/MEDIUM/LOW), confidence on CLAIM.",
     "One trust value for both.",
     "A reliable source can make one doubtful statement and a weak source can state "
     "something certain. Q9 orders contradictions by source reliability, Q5 filters by "
     "claim confidence; merging them would break both."),
    ("Every start and end is a range of years (from-to), unknown bounds left NULL.",
     "One exact DATE column, or guessing a midpoint year.",
     "'About 1920' and '1935 or 1937' cannot be stored as one date without inventing "
     "precision. NULL means unknown, never a guessed year."),
    ("Contradictions are detected on definite cores (start_to..end_from) with strict <.",
     "Widest possible ranges, or <= overlap.",
     "Widest ranges make vague claims contradict everything. <= counts a same-year "
     "handover as a contradiction. Cores + strict < report only definite conflicts."),
    ("claim_type with exactly one target, enforced by chk_claim_target.",
     "Two claim tables (ownership claims, event claims), or no constraint.",
     "One table keeps evidence, confidence and wording in one place for Q3/Q10 and "
     "PERIOD_EVIDENCE. The CHECK stops a claim naming an owner and an event, or neither."),
    ("An EVENT claim must date an event of the same object (composite FK).",
     "Plain FK to event(event_id).",
     "A plain FK allows a claim about the vase to date an event of the panel. The "
     "composite FK (event_id, object_id) makes that row impossible to insert."),
]

EDGE_CASES = [
    ("Same-year handover", "Plate: Becker until 1936, City Museum from 1936 (claims 9/10).",
     "Q3 must stay silent: cores touch at 1936, strict < means no overlap."),
    ("Unknown start", "Weber family, until about 1920 (claim 11); Weber panel, until 1930 (claim 12).",
     "COALESCE uses the known end year: claim 11 contradicts nobody, claim 12 "
     "contradicts Kaufmann 1920-1938 and Q3 reports pair (5,12)."),
    ("Same owner, two sources", "Kaufmann in the catalogue and in his letter (claims 1/4).",
     "Agreement on the owner is not a contradiction: Q3 requires different owners."),
    ("Weak support only", "Hartmann period supported only by a POSSIBLE oral interview.",
     "Q5 lists it: support exists but is not CERTAIN or PROBABLE."),
    ("No evidence at all", "City Museum period for the vase.",
     "Q5 lists it: NOT EXISTS also catches periods with zero evidence rows."),
    ("Contradiction from a weak source", "Interview (LOW) against Kaufmann's panel period.",
     "Q9 shows it, ordered after the MEDIUM-reliability contradiction."),
    ("Compatible date uncertainty", "Sale dated '1935-1937' vs '1935'.",
     "Q10 stays silent: overlapping ranges can both be true."),
    ("Disjoint dates", "Sale dated 1935 vs 1937.",
     "Q10 reports the pair: both cannot be the exact year."),
]

QA = [
    ("Why is CLAIM separate from OWNERSHIP_PERIOD?",
     "A claim is what a source says; a period is what the museum currently concludes. "
     "Separating them lets contradictory, uncertain evidence be stored without lying, "
     "and lets queries find the disagreements instead of hiding them."),
    ("What makes one CLAIM different from another?",
     "Its claim_id. The same source can make several statements about the same object "
     "(the Lepke catalogue dates the sale and names the owner), so (source, object) "
     "cannot identify a claim."),
    ("Reliability or confidence: what is the difference?",
     "Reliability belongs to the source (how trustworthy the witness is overall: "
     "HIGH/MEDIUM/LOW). Confidence belongs to one claim (how strongly that single "
     "statement is believed: CERTAIN to DOUBTFUL). They are independent."),
    ("Why year ranges instead of one date?",
     "Because the story's dates are 'about 1920' and '1935 or 1937'. One exact date "
     "would invent precision the museum does not have."),
    ("What is the core of a claim?",
     "start_to to end_from: the span in which the named owner definitely held the "
     "object under that claim. Q3 overlaps cores, so vague claims do not create "
     "false contradictions."),
    ("Why strict < in Q3 and not <=?",
     "With <=, 'A until 1936' and 'B from 1936' would overlap at 1936 and be reported "
     "as a contradiction. That is a normal handover, so the comparison is strict."),
    ("What if a claim's start is unknown?",
     "The known end year still proves ownership in that year: 'until 1930' means the "
     "owner held it in 1930. Q3 uses COALESCE to fall back to that year, so the claim "
     "is compared. Only two current owners with no end year cannot be compared."),
    ("Why can a claim not name an owner and date an event?",
     "Because then nobody could tell what the statement asserts. chk_claim_target "
     "forces exactly one target, chosen by claim_type."),
    ("Where does stance live, and why there?",
     "In PERIOD_EVIDENCE, because stance depends on the (period, claim) pair: the same "
     "claim can support one period and contradict another. That is also the 2NF argument."),
]

DRILLS = [
    ("A source can cite another source (a book quoting an archive).",
     "New recursive M:N relationship SOURCE cites SOURCE.",
     "New SOURCE_CITATION (citing_source_id, cited_source_id). CLAIM unchanged; "
     "reliability could later be derived, but is still stored."),
    ("Record which curator entered each claim, and when.",
     "New role + attributes on CLAIM.",
     "claim.recorded_by FK -> PERSON, claim.recorded_on DATE. Relationships #1-#5 unchanged."),
    ("A claim can be retracted by its source.",
     "New attribute + filter in queries.",
     "claim.retracted_on DATE (NULL = active). Q3/Q5/Q9/Q10 add retracted_on IS NULL; "
     "the row stays for audit, it is not deleted."),
    ("Confidence becomes a percentage.",
     "Attribute type change + CHECK 0-100.",
     "claim.confidence_pct replaces the scale; Q5 threshold becomes e.g. >= 70. "
     "We would argue against it: it pretends to a precision curators do not have."),
    ("One claim can be about several objects (a catalogue entry listing a set).",
     "Relationship #2 becomes M:N.",
     "New CLAIM_OBJECT (claim_id, object_id); drop claim.object_id. Q3 joins through it "
     "and the same-object composite FK for EVENT claims must be redesigned."),
]

AI_NOTE = ("AI tools were used as drafting and review aids during preparation. "
           "All design decisions were checked against the team model, and the queries "
           "were executed on Member 4's test data (21 of 21 tests passed on SQL Server 2022).")
