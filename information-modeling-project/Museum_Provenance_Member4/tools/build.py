"""Build Member 4 documents and slides from tools/content.py.

Run: python tools/build.py
Needs: python-docx, reportlab, python-pptx (pip install python-docx reportlab python-pptx)
Outputs:
  docs/Member4_Solution_Sections.docx
  docs/Member4_Technical_Documentation.pdf
  presentation/Member4_Slides.pptx
(Slides PDF is made from the PPTX with LibreOffice; see README.)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as C

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DOCS = os.path.join(ROOT, "docs")
PRES = os.path.join(ROOT, "presentation")
DIAG = os.path.join(ROOT, "diagrams")
PG = os.path.join(ROOT, "sql")
os.makedirs(DOCS, exist_ok=True)
os.makedirs(PRES, exist_ok=True)

NAVY = "1F3A5F"
TEAL = "0F766E"
GOLD = "B45309"


def sql(name):
    return open(os.path.join(PG, name)).read().strip()


def query_results():
    path = os.path.join(ROOT, "tests", "results.json")
    if os.path.exists(path):
        d = json.load(open(path))
        return d["passed"], d["total"]
    return None, None


# ------------------------------------------------------------------ DOCX
def build_docx():
    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    def h(text, level=1):
        p = doc.add_heading(text, level=level)
        for r in p.runs:
            r.font.color.rgb = RGBColor.from_string(NAVY)
        return p

    def table(headers, rows):
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = "Light Grid Accent 1"
        for i, head in enumerate(headers):
            cell = t.rows[0].cells[i]
            cell.text = head
            for par in cell.paragraphs:
                for r in par.runs:
                    r.bold = True
        for row in rows:
            cells = t.add_row().cells
            for i, val in enumerate(row):
                cells[i].text = str(val)
        doc.add_paragraph()

    def code(text):
        for line in text.splitlines():
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(line if line else " ")
            r.font.name = "Consolas"
            r.font.size = Pt(8.5)

    title = doc.add_heading("Museum Provenance: Member 4 sections", level=0)
    for r in title.runs:
        r.font.color.rgb = RGBColor.from_string(NAVY)
    doc.add_paragraph(C.SCOPE + " These sections are written to drop into the team's "
                      "solution document (Member 1 assembles it).")

    h("Entity classes: SOURCE, CLAIM, PERIOD_EVIDENCE")
    table(["Entity", "What makes an instance", "Identifier", "Attributes"],
          C.ENTITIES)
    doc.add_paragraph(
        "Design principle: evidence is stored separately from conclusions. A CLAIM is "
        "what a source says, kept even when it disagrees with other claims; an "
        "OWNERSHIP_PERIOD is the museum's current best reconstruction. If only the "
        "concluded owner were stored, contradictions, confidence and the provenance of "
        "the conclusion would be lost, and the museum would appear to know more than "
        "it does.")
    doc.add_paragraph(
        "Reliability (HIGH/MEDIUM/LOW) is a property of the source: how trustworthy "
        "the document or witness is overall. Confidence (CERTAIN/PROBABLE/POSSIBLE/"
        "DOUBTFUL) is a property of one claim: how strongly that single statement is "
        "believed. The two are independent, so both are recorded.")

    h("Uncertainty design")
    table(["Confidence", "Meaning"], C.CONFIDENCE)
    doc.add_paragraph(
        "An uncertain date is a range of years. start_from-start_to gives the earliest "
        "and latest years in which ownership could have started; end_from-end_to does "
        "the same for its end. Unknown bounds are NULL, never guessed. The claim core, "
        "start_to to end_from, is the span in which the named owner definitely held "
        "the object under that claim. Contradiction detection uses cores, so vague "
        "claims do not create false conflicts.")

    h("Relationships #1-#5 (two sentences each)")
    table(["#", "Relationship", "Sentence 1", "Sentence 2", "Type"],
          C.RELATIONSHIPS)
    doc.add_paragraph(
        "Relationships #3 and #4 are optional on the CLAIM side because a claim is "
        "either an ownership claim naming a party or an event claim dating an event; "
        "chk_claim_target enforces exactly one of the two.")

    h("Queries Q3, Q5, Q9, Q10")
    for name, file, blurb in [
        ("Q3 - Pairs of claims that contradict each other about the owner in the same period",
         "03_q3_contradicting_claims.sql",
         "Self-join on CLAIM: same object, different owners, overlapping definite "
         "cores. claim_id < prevents mirror pairs; strict < means a same-year "
         "handover is not a contradiction."),
        ("Q5 - Weakly documented ownership periods",
         "04_q5_weakly_documented.sql",
         "Periods with no supporting claim of confidence CERTAIN or PROBABLE, "
         "including periods with no evidence at all."),
        ("Q9 - Claims contradicting accepted periods, with source reliability",
         "05_q9_contradicting_accepted.sql",
         "Ordered HIGH reliability first, so the most serious contradictions "
         "surface first."),
        ("Q10 - Two different dates claimed for the same event",
         "06_q10_two_dates_one_event.sql",
         "Disjoint claimed ranges disagree; overlapping ranges are compatible "
         "uncertainty and are not reported. Example: the vase sale, 1935 vs 1937."),
    ]:
        h(name, level=2)
        doc.add_paragraph(blurb)
        code(sql(file))

    h("Known limit of Q3")
    doc.add_paragraph("Q3 cannot compare two claims whose end is empty, including two different "
                      "current owners: CLAIM has no is_ongoing column, so an ongoing claim looks "
                      "the same as one with an unknown end.")

    h("Citation")
    doc.add_paragraph(C.AI_NOTE)

    out = os.path.join(DOCS, "Member4_Solution_Sections.docx")
    doc.save(out)
    print("wrote", out)


# ------------------------------------------------------------------- PDF
def build_pdf():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (BaseDocTemplate, Frame, Image, PageBreak,
                                    PageTemplate, Paragraph, Spacer, Table,
                                    TableStyle, KeepTogether)
    from reportlab.lib.enums import TA_LEFT

    navy = colors.HexColor("#" + NAVY)
    teal = colors.HexColor("#" + TEAL)
    gold = colors.HexColor("#" + GOLD)
    light = colors.HexColor("#EEF4F8")
    grey = colors.HexColor("#64748B")

    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("t", parent=styles["Title"], textColor=navy, fontSize=24, leading=28)
    s_sub = ParagraphStyle("sub", parent=styles["Normal"], alignment=1, textColor=grey, fontSize=12)
    s_h1 = ParagraphStyle("h1", parent=styles["Heading1"], textColor=navy, fontSize=15,
                          spaceBefore=16, spaceAfter=8)
    s_h2 = ParagraphStyle("h2", parent=styles["Heading2"], textColor=teal, fontSize=12.5,
                          spaceBefore=12, spaceAfter=6)
    s_body = ParagraphStyle("b", parent=styles["Normal"], fontSize=10.5, leading=15,
                            spaceAfter=7, alignment=TA_LEFT)
    s_cell = ParagraphStyle("c", parent=styles["Normal"], fontSize=9, leading=12)
    s_cell_b = ParagraphStyle("cb", parent=s_cell, fontName="Helvetica-Bold", textColor=colors.white)
    s_code = ParagraphStyle("code", parent=styles["Code"], fontSize=7.8, leading=10,
                            fontName="Courier", leftIndent=6, spaceAfter=2)
    s_cap = ParagraphStyle("cap", parent=styles["Normal"], fontSize=9, textColor=grey,
                           alignment=1, spaceBefore=4, spaceAfter=10)

    def P(text, style=s_body):
        return Paragraph(text, style)

    def tbl(headers, rows, widths):
        data = [[Paragraph(h, s_cell_b) for h in headers]]
        for row in rows:
            data.append([Paragraph(str(v), s_cell) for v in row])
        t = Table(data, colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), navy),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, light]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        return t

    def code_block(text):
        lines = []
        for line in text.splitlines():
            esc = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            esc = esc.replace(" ", "&nbsp;") if line.startswith(" ") else esc
            lines.append(Paragraph(esc if esc.strip() else "&nbsp;", s_code))
        t = Table([[lines]], colWidths=[17 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        return t

    def img(name, caption, width=16.5 * cm):
        path = os.path.join(DIAG, name)
        from PIL import Image as PILImage
        iw, ih = PILImage.open(path).size
        return [Image(path, width=width, height=width * ih / iw), P(caption, s_cap)]

    passed, total = query_results()
    story = []
    story.append(Spacer(1, 3.2 * cm))
    story.append(P("Museum Provenance", ParagraphStyle("k", parent=s_sub, fontSize=13, textColor=gold)))
    story.append(P("Member 4 Technical Documentation", s_title))
    story.append(P("Information Modeling - Museum Provenance<br/>"
                   "Sources, claims and uncertainty", s_sub))
    story.append(Spacer(1, 1.2 * cm))
    story.append(P("\"We separated what the sources say (claims) from what the museum "
                   "concludes (ownership periods). That is how the database answers "
                   "ownership questions without pretending to know more than it does.\"",
                   ParagraphStyle("q", parent=s_body, alignment=1, fontSize=12,
                                  leading=17, textColor=navy)))
    story.append(PageBreak())

    story.append(P("1. Scope and responsibilities", s_h1))
    story.append(P(C.SCOPE))
    story.append(tbl(["ID", "Task", "Where"], C.TASKS, [1.8 * cm, 11.5 * cm, 3.7 * cm]))
    story.append(P("Shared team duties also apply: one real problem in the problems log, "
                   "cross-review of Member 5's part, explaining the whole model, the "
                   "surprise-change drill and the timed rehearsal. Member 3 reviews this "
                   "part (cross-review ring 3 -&gt; 4)."))

    story.append(P("2. SOURCE: the witness", s_h1))
    story.append(P("A SOURCE is a document or testimony that says something about an "
                   "object's history. Two sources remain distinct even when they say the "
                   "same thing, because they are different witnesses: they may differ in "
                   "author, year, reference and reliability. Reliability is HIGH, MEDIUM "
                   "or LOW, and it belongs to the source as a whole."))
    story.append(tbl(["Entity", "What makes an instance", "Identifier", "Attributes"],
                     [C.ENTITIES[0]], [2.6 * cm, 5.2 * cm, 4.2 * cm, 5 * cm]))

    story.append(P("3. CLAIM: one statement", s_h1))
    story.append(P("A CLAIM is one statement made by one source about one object: either "
                   "who owned it (OWNERSHIP) or when an event happened (EVENT). The same "
                   "source can make many claims, and the same object can be the subject "
                   "of many conflicting claims, so claim identity cannot be the pair "
                   "(source, object). Exactly one target is set, enforced by "
                   "chk_claim_target: an OWNERSHIP claim has owner_party_id and no "
                   "event_id; an EVENT claim has event_id and no owner_party_id. An EVENT "
                   "claim must date an event of the same object it is about, enforced by "
                   "the composite foreign key (event_id, object_id)."))
    story.append(tbl(["Entity", "What makes an instance", "Identifier", "Attributes"],
                     [C.ENTITIES[1]], [2.6 * cm, 5.2 * cm, 4.2 * cm, 5 * cm]))
    story.append(P("Worked example: sold in 1935 or 1937?", s_h2))
    story.append(P("A 1935 sale catalogue states that the vase was sold in 1935, while a "
                   "family letter states that the same vase was sold in 1937. The model "
                   "stores two sources and two separate claims about the vase, each with "
                   "its own year and its own confidence. Neither claim overwrites the "
                   "other, and no single date is forced into the record as fact: the "
                   "disagreement stays visible for curators, and Q10 can surface it."))
    story += img("vase_claims.png", "Figure 1 - Claims about the bronze vase, with source reliability and claim confidence.")

    story.append(P("4. PERIOD_EVIDENCE: evidence meets conclusion", s_h1))
    story.append(P("PERIOD_EVIDENCE links a claim to an ownership period with a stance: "
                   "SUPPORTS or CONTRADICTS. The relationship is many-to-many: one claim "
                   "can bear on several periods, and one period can rest on many claims. "
                   "The composite primary key (period_id, claim_id) prevents recording "
                   "the same claim against the same period twice. Stance lives here, not "
                   "on CLAIM, because it depends on the pair: the same claim can support "
                   "one period and contradict another."))
    story.append(tbl(["Entity", "What makes an instance", "Identifier", "Attributes"],
                     [C.ENTITIES[2]], [3.2 * cm, 5.4 * cm, 4 * cm, 4.4 * cm]))
    story.append(P("Design principle: evidence is stored separately from conclusions. "
                   "If only the concluded owner were stored, contradictions, confidence "
                   "and the provenance of the conclusion would be lost. Keeping claims "
                   "allows curators to revisit a period when new evidence appears, and "
                   "allows queries to find disagreements instead of hiding them."))

    story.append(P("5. Uncertainty design", s_h1))
    story.append(P("Uncertainty is recorded in two ways: a confidence level on each "
                   "claim, and year ranges instead of falsely exact years. Reliability "
                   "and confidence are independent: a generally reliable source can still "
                   "make one doubtful statement, and a weak source can happen to state "
                   "something certain."))
    story.append(tbl(["Confidence", "Meaning"], C.CONFIDENCE, [4 * cm, 13 * cm]))
    story.append(P("An uncertain date is a range. start_from-start_to gives the earliest "
                   "and latest years in which ownership could have started; "
                   "end_from-end_to does the same for its end. Unknown bounds are NULL, "
                   "never guessed. The claim core - start_to to end_from - is the span "
                   "in which the named owner definitely held the object under that "
                   "claim. Contradiction detection uses cores, so vague claims do not "
                   "create false conflicts: two claims contradict each other on ownership "
                   "only when their definite spans overlap and they name different owners."))
    story += img("core_overlap.png", "Figure 2 - Definite cores and strict <: overlap is a contradiction, a same-year handover is not.")

    story.append(P("6. Relationships #1-#5", s_h1))
    story.append(P("Each relationship is written as two sentences. must means mandatory "
                   "(the foreign key is NOT NULL), may means optional. The side that says "
                   "'exactly one' receives the foreign key; M:N becomes a linking table."))
    story.append(tbl(["#", "Relationship", "Sentence 1", "Sentence 2", "Type"],
                     C.RELATIONSHIPS,
                     [0.9 * cm, 3.4 * cm, 5.2 * cm, 5.2 * cm, 2.3 * cm]))
    story += img("member4_chen.png", "Figure 3 - Conceptual E-R diagram for Member 4's part (Chen notation).")
    story += img("member4_crowsfoot.png", "Figure 4 - Crow's Foot diagram, relationships #1-#5.")

    story.append(P("7. Logical model and 3NF", s_h1))
    story.append(P("source(<b><u>source_id</u></b>, title, source_type, author, pub_year, "
                   "reference, reliability)<br/>"
                   "claim(<b><u>claim_id</u></b>, <i>source_id</i> -&gt; source, "
                   "<i>object_id</i> -&gt; museum_object, claim_type, "
                   "<i>owner_party_id</i> -&gt; party, <i>event_id</i> -&gt; event, "
                   "start_from, start_to, end_from, end_to, confidence, wording, page_ref)<br/>"
                   "period_evidence(<b><u><i>period_id</i></u></b> -&gt; ownership_period, "
                   "<b><u><i>claim_id</i></u></b> -&gt; claim, stance)"))
    story.append(tbl(["Normal form", "How it holds here"], [
        ("1NF", "No lists in a cell: one claim per row, one stance per evidence row. "
                "Original wording is one text value, not a repeating group."),
        ("2NF", "period_evidence has a composite key; stance depends on the whole "
                "(period, claim) pair, not on either half alone."),
        ("3NF", "Source facts (author, reliability) live in source and owner names live "
                "in party. One exception, noted by Member 3: in an EVENT claim event_id "
                "also determines object_id. object_id is kept because OWNERSHIP claims "
                "need it, and the composite foreign key (event_id, object_id) stops the "
                "two from disagreeing."),
    ], [3 * cm, 14 * cm]))
    story += img("logical_source_claim.png", "Figure 5 - Logical model for SOURCE, CLAIM and PERIOD_EVIDENCE.")

    story.append(P("8. Constraints that protect the evidence layer", s_h1))
    story.append(tbl(["Constraint", "What it prevents"], [
        ("chk_claim_target", "A claim naming an owner and dating an event, or neither."),
        ("chk_claim_confidence", "Confidence outside CERTAIN/PROBABLE/POSSIBLE/DOUBTFUL."),
        ("chk_source_reliability", "Reliability outside HIGH/MEDIUM/LOW."),
        ("chk_claim_*_range / _core", "Inverted year ranges and impossible cores "
                                      "(start_to after end_from)."),
        ("fk_claim_event_same_object", "An EVENT claim dating an event of a different object."),
        ("pk_period_evidence", "The same claim recorded twice against the same period."),
        ("chk_evidence_stance", "Stance outside SUPPORTS/CONTRADICTS."),
    ], [5.5 * cm, 11.5 * cm]))
    story.append(P("For Member 5: the team's logical model does not record the range and "
                   "core checks or the composite foreign key "
                   "(which also needs UNIQUE (event_id, object_id) on event). They have to be "
                   "in 01_schema.sql for the team database to enforce them."))
    story.append(P("Rules a single-table CHECK cannot express are covered by "
                   "07_integrity_checks.sql, where every query must return 0 rows: "
                   "evidence linking a claim to a period of a different object, target "
                   "mismatches, cross-object event claims, inverted ranges and values "
                   "outside the agreed scales."))

    story.append(P("9. SQL queries", s_h1))
    queries = [
        ("9.1 Q3 - Contradicting claim pairs (required query)",
         "03_q3_contradicting_claims.sql",
         "Pairs of ownership claims about the same object that name different owners "
         "whose definite cores overlap. The self-join pairs each claim with another "
         "claim about the same object; claim_id &lt; prevents mirror pairs and "
         "self-pairs; cores overlap when each core starts before the other core ends. "
         "The strict &lt; means a same-year handover is not reported. A claim with one "
         "unknown bound still proves ownership in the year it does know - 'until 1930' "
         "means the owner held it in 1930 - so COALESCE falls back to that known year "
         "and the claim is compared too.",
         "Fixture result: 6 pairs - (1,2), (2,3), (2,4) on the vase, (5,6) and (5,12) "
         "on the panel, (7,8) on the pendant. Pair (5,12) is the unknown-start case: "
         "Weber 'until 1930' against Kaufmann 1920-1938. The plate handover (claims "
         "9/10), claim 11 and the same-owner pair (1,4) correctly do not appear."),
        ("9.2 Q5 - Weakly documented periods",
         "04_q5_weakly_documented.sql",
         "Ownership periods with no supporting claim of confidence CERTAIN or "
         "PROBABLE. NOT EXISTS also catches periods with no evidence rows at all, "
         "which an inner join would silently drop.",
         "Fixture result: 9 periods. Periods 3 and 5 have only POSSIBLE support; "
         "6, 8, 9, 10, 11, 16 and 17 have no evidence yet."),
        ("9.3 Q9 - Claims contradicting accepted periods",
         "05_q9_contradicting_accepted.sql",
         "Every ownership_period row is the museum's accepted reconstruction (there "
         "is no separate acceptance-status column), so the filter is stance = "
         "CONTRADICTS. Ordering by source reliability, HIGH first, puts the most "
         "serious contradictions in front of the curator first.",
         "Fixture result: claim 2 (MEDIUM reliability) before claim 12 (LOW)."),
        ("9.4 Q10 - Two dates claimed for one event",
         "06_q10_two_dates_one_event.sql",
         "Pairs of event claims about the same event whose claimed year ranges are "
         "disjoint. Overlapping ranges are compatible uncertainty and are not "
         "reported.",
         "Fixture result: the vase sale, 1935 (catalogue) vs 1937 (letter). The "
         "'1935-1937' claim overlaps both and correctly does not appear."),
    ]
    for title, file, blurb, result in queries:
        story.append(P(title, s_h2))
        story.append(P(blurb))
        story.append(code_block(sql(file)))
        story.append(Spacer(1, 0.25 * cm))
        story.append(P("<b>Result on the test fixture.</b> " + result))

    story.append(P("10. Edge cases and assumptions", s_h1))
    story.append(tbl(["Case", "In the fixture", "Expected behaviour"],
                     C.EDGE_CASES, [4.2 * cm, 6 * cm, 6.8 * cm]))
    story.append(P("Assumptions carried from the client interview: one owner per period "
                   "(co-owners are one FAMILY party); dates are year-level; when sources "
                   "disagree the museum keeps a current best reconstruction but every "
                   "claim stays stored; confidence is a fixed scale plus original wording."))

    story.append(P("11. Testing", s_h1))
    if passed is not None:
        story.append(P(f"The SQL Server (T-SQL) scripts were executed against the Member 4 test "
                       f"fixture: <b>{passed} of {total} tests passed</b> on SQL Server "
                       f"2022 (tests/run_tests.py). The suite checks the four queries, "
                       f"the negative cases that must not appear, the integrity checks "
                       f"(0 rows), and 12 inserts that must be rejected. SQL Server "
                       f"only, the team's common DBMS - no second dialect "
                       f"copy to drift out of sync."))
    story.append(P("The fixture is invented test data built on Member 3's test rows, not the "
                   "team's final sample data, and "
                   "the test schema is not Member 5's schema. Against the team database, "
                   "run only the query files (03-07). Column names follow the team's "
                   "logical model: claim.owner_party_id and ownership_period.owner_id "
                   "are the same party role in two tables, not an inconsistency."))

    story.append(P("12. Design decisions and rejected alternatives", s_h1))
    story.append(tbl(["Decision", "Rejected alternative", "Why"],
                     C.DECISIONS, [5.4 * cm, 4.6 * cm, 7 * cm]))

    story.append(P("13. Limitations and dependencies", s_h1))
    story.append(P("Q5 and Q9 depend on Member 3's ownership periods and on evidence "
                   "links being recorded; a period with no PERIOD_EVIDENCE rows may mean "
                   "'undocumented' or simply 'not yet linked', and only the team can "
                   "tell which. Q3 reports definite contradictions only: possible "
                   "contradictions inside the uncertain ends of ranges are deliberately "
                   "not reported, mirroring Member 3's definite/possible split in Q1/Q1P. "
                   "Q3 also cannot compare two claims whose end is empty, including two different "
                   "current owners: CLAIM has no is_ongoing column, so an ongoing claim looks "
                   "the same as one with an unknown end. Fixing it needs a team change to the "
                   "logical model. "
                   "Final column names depend on Member 5's schema; if they differ, only "
                   "names in the queries change, not their logic. Reliability and "
                   "confidence are curator judgements stored as data; the database can "
                   "enforce the scales, not the judgements."))

    story.append(P("14. Presentation outline: Part 5, 1.5 minutes", s_h1))
    story.append(P("Slide 1: the separation of claims from ownership periods, the "
                   "confidence scale and PERIOD_EVIDENCE. Slide 2: the vase claims "
                   "diagram (Figure 1) and the 1935-or-1937 sale. Slide 3: definite "
                   "cores and Q3 (Figure 2). Slide 4 is backup: Q3 line by line and "
                   "the Q5/Q9/Q10 results."))

    story.append(P("15. Design questions and answers", s_h1))
    story.append(tbl(["Question", "Answer"], C.QA, [6 * cm, 11 * cm]))

    story.append(P("16. Surprise-change drills", s_h1))
    story.append(tbl(["New rule", "Type of change", "Tables that change"],
                     C.DRILLS, [5.4 * cm, 4.4 * cm, 7.2 * cm]))

    story.append(P("17. Citation", s_h1))
    story.append(P(C.AI_NOTE))

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(grey)
        canvas.drawString(2 * cm, 1.2 * cm, "Museum Provenance - Member 4")
        canvas.drawRightString(19 * cm, 1.2 * cm, f"Page {doc.page}")
        canvas.restoreState()

    out = os.path.join(DOCS, "Member4_Technical_Documentation.pdf")
    doc = BaseDocTemplate(out, pagesize=A4,
                          leftMargin=2 * cm, rightMargin=2 * cm,
                          topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                          title="Museum Provenance - Member 4 Technical Documentation",
                          author="Member 4")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=footer)])
    doc.build(story)
    print("wrote", out)


# ---------------------------------------------------------------- Slides
def build_slides():
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    navy = RGBColor.from_string(NAVY)
    teal = RGBColor.from_string(TEAL)
    gold = RGBColor.from_string(GOLD)
    grey = RGBColor.from_string("64748B")
    white = RGBColor.from_string("FFFFFF")

    def bg(slide, color):
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = color

    def text(slide, x, y, w, h, value, size=24, bold=False, color=navy,
             align=PP_ALIGN.LEFT):
        box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = box.text_frame
        tf.word_wrap = True
        lines = value.split("\n")
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = line
            p.font.size = Pt(size)
            p.font.bold = bold
            p.font.color.rgb = color
            p.font.name = "Calibri"
            p.alignment = align
            p.space_after = Pt(6)
        return box

    def notes(slide, value):
        slide.notes_slide.placeholders[1].text = value

    # Slide 1 - the idea
    s = prs.slides.add_slide(blank)
    bg(s, white)
    text(s, 0.7, 0.5, 12, 1, "What the sources say, kept apart from what we conclude",
         34, True, navy)
    text(s, 0.7, 1.7, 7.6, 4.6,
         "SOURCE  a witness, reliability HIGH / MEDIUM / LOW\n"
         "CLAIM  one statement, confidence CERTAIN to DOUBTFUL\n"
         "PERIOD_EVIDENCE  supports or contradicts a period\n\n"
         "Dates are year ranges. Unknown stays unknown.\n"
         "Contradictions are stored, not deleted.",
         23, False, navy)
    text(s, 8.7, 1.9, 3.9, 3.4,
         "\"Without pretending\nto know more\nthan it does.\"", 27, True, gold)
    text(s, 0.7, 6.7, 12, 0.5, "Member 4 - Sources, claims and uncertainty (Part 5)",
         15, False, grey)
    notes(s, "Part 5: sources, claims, confidence, evidence.")

    # Slide 2 - vase claims image
    s = prs.slides.add_slide(blank)
    bg(s, white)
    text(s, 0.7, 0.35, 12, 0.8, "The vase: sold in 1935 or 1937? Both claims stay.",
         30, True, navy)
    s.shapes.add_picture(os.path.join(DIAG, "vase_claims.png"),
                         Inches(0.7), Inches(1.25), width=Inches(11.9))
    notes(s, "Vase claims; sale dated 1935 vs 1937.")

    # Slide 3 - core / Q3
    s = prs.slides.add_slide(blank)
    bg(s, white)
    text(s, 0.7, 0.35, 12, 0.8, "Q3: contradictions we can prove, handovers we ignore",
         30, True, navy)
    s.shapes.add_picture(os.path.join(DIAG, "core_overlap.png"),
                         Inches(0.7), Inches(1.25), width=Inches(11.9))
    notes(s, "Q3 definite cores; same-year handover excluded.")

    # Slide 4 - backup
    s = prs.slides.add_slide(blank)
    bg(s, white)
    text(s, 0.7, 0.4, 12, 0.9, "Backup: Q3 line by line, and Q5 / Q9 / Q10",
         30, True, navy)
    text(s, 0.7, 1.5, 12, 5.4,
         "Self-join CLAIM x CLAIM, same object, different owners\n"
         "claim_id <  : each pair once, never a claim with itself\n"
         "COALESCE(start_to, end_from) < COALESCE(other end_from, start_to)\n"
         "Strict <  : same-year handover is not a contradiction\n"
         "Unknown bound  : COALESCE uses the known year ('until 1930')\n\n"
         "Q5  periods with no CERTAIN/PROBABLE support\n"
         "Q9  claims contradicting accepted periods, HIGH reliability first\n"
         "Q10  two disjoint dates for one event (1935 vs 1937)\n\n"
         "Fixture: 21 of 21 tests passed (SQL Server 2022).",
         22, False, navy)
    notes(s, "Backup slide. Use only if asked to explain Q3 or the other queries.")

    out = os.path.join(PRES, "Member4_Slides.pptx")
    prs.save(out)
    print("wrote", out)



if __name__ == "__main__":
    build_docx()
    build_pdf()
    build_slides()
