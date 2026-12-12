"""Write Member 1's solution-document sections to ../Member1_Solution_Sections.docx.

Same text as section 2 of the guide (both come from content.py). Paste or merge it into
the team's solution document. Run: python tools/build_docx.py  (needs python-docx)
"""
import os

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import content as C

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
NAVY = RGBColor(0x1F, 0x3A, 0x5F)


def shade(cell, hex_fill):
    pr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_fill)
    pr.append(sh)


def repeat_header(row):
    tr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader")
    h.set(qn("w:val"), "true")
    tr.append(h)


def add_table(doc, head, rows, widths, bold_cols=(0,), pick=None):
    t = doc.add_table(rows=1, cols=len(head))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    repeat_header(t.rows[0])
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v))
            r.font.size = Pt(8.5)
            r.bold = i in bold_cols
            if pick and pick(k):
                shade(cells[i], "E6F4F1")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, m, Cm(1.8))
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    for name in ("Heading 1", "Heading 2"):
        doc.styles[name].font.color.rgb = NAVY

    doc.add_heading("Museum Provenance: solution document, Member 1 sections", 0)
    doc.add_paragraph("Problem statement, client questions, difficult cases, entity definitions, relationship "
                      "sentences, design decisions, limits, extras and citation. The E-R diagram image goes "
                      "after section 5 (diagrams/er_diagram_crowsfoot.png or er_diagram_chen.png).")

    doc.add_heading("1. The business problem in our own words", 1)
    for p in C.PROBLEM:
        doc.add_paragraph(p)
    doc.add_heading("Key idea", 2)
    doc.add_paragraph(C.KEY_IDEA)

    doc.add_heading("2. Client interview: questions and assumptions", 1)
    add_table(doc, ["#", "Question for the client", "Our assumption", "Effect on the model"],
              [(i, q, a, e) for i, (q, a, e, _) in enumerate(C.QUESTIONS, 1)], [1, 8, 8.5, 8.6], (0, 1))

    doc.add_heading("3. Difficult cases hidden in the story", 1)
    add_table(doc, ["#", "In the story", "Hidden problem", "How the model handles it", "Proved by"],
              [(i, *c) for i, c in enumerate(C.CASES, 1)], [1, 5.5, 6.5, 10, 3.1], (0, 1))

    doc.add_heading("4. Entity classes", 1)
    add_table(doc, ["Entity class", "What makes something an instance", "What makes each one different", "Main attributes"],
              C.ENTITIES, [4.3, 9.5, 6.3, 6])
    doc.add_heading("Associative entities", 2)
    add_table(doc, ["Associative entity", "Meaning", "Identifier", "Own attributes"], C.ASSOCIATIVE, [5.5, 10, 5.6, 5])

    doc.add_heading("5. Relationships in two sentences", 1)
    doc.add_paragraph("must = mandatory, may = optional; exactly one / one or more = cardinality. "
                      "#22 was added while assembling: the logical model has EXHIBITION.organiser_id.")
    add_table(doc, ["#", "Relationship", "Sentence 1", "Sentence 2", "Type", "By"],
              C.RELATIONSHIPS, [1, 5.2, 7, 7, 3.4, 2.5], (0, 1))
    doc.add_paragraph("[Insert the E-R diagram image here.]")

    doc.add_heading("6. Design decisions and rejected alternatives", 1)
    add_table(doc, ["#", "Decision", "Rejected alternative", "Why"], C.DECISIONS, [1, 8.5, 5.5, 11.1], (0, 1))
    doc.add_heading("Known limits of the model", 2)
    for x in C.LIMITS:
        doc.add_paragraph(x, style="List Bullet")
    doc.add_heading("Extras", 2)
    for x in C.EXTRAS:
        doc.add_paragraph(x, style="List Bullet")

    doc.add_heading("7. Citation note", 1)
    for p in C.CITATION:
        doc.add_paragraph(p)

    out = os.path.join(ROOT, "Member1_Solution_Sections.docx")
    doc.save(out)
    print(f"{os.path.basename(out)} written")


if __name__ == "__main__":
    main()
