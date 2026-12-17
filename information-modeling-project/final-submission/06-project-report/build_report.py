#!/usr/bin/env python3
"""Build the full project report (Word) for the Museum Provenance project.

Run: python build_report.py      (needs python-docx, Pillow, matplotlib)
Writes Museum_Provenance_Project_Report.docx next to this file. Export the PDF with Word
(File > Save as PDF) or any DOCX-to-PDF tool; Word also fills in the table of contents.
"""
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "path"
import matplotlib.pyplot as plt  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
IMG = HERE / "images"
GEN = HERE / "generated"
GEN.mkdir(exist_ok=True)
OUT = HERE / "Museum_Provenance_Project_Report.docx"

NAVY, GOLD, TERRA, CREAM, GREY, TEAL = "1F3A5F", "B08D3C", "A8462B", "F6F1E7", "5B6B7B", "1A7F8A"
HEAD_FONT, BODY_FONT = "Georgia", "Calibri"
CREDITS = {c["key"]: c for c in json.loads((IMG / "credits.json").read_text(encoding="utf-8"))}

TEAM = [
    ("Member 1", "Anthony Hany Hamdy", "Team lead, story, client interview, E-R diagram, solution document, final integration"),
    ("Member 2", "Doha Mostafa", "Objects, fragments, locations, loans and exhibitions (Q2, Q2b, Q7)"),
    ("Member 3", "Sondos Ahmed", "Owners, ownership periods and events (Q1, Q4, Q6, Q8)"),
    ("Member 4", "Mohamed Khaled Eissa", "Sources, claims and uncertainty (Q3, Q5, Q9, Q10)"),
    ("Member 5", "Youstina Emad", "Logical model, normalization, SQL schema and constraint tests"),
    ("Member 6", "Sarah Sayed", "Integrated sample data, queries, problems log, demo and the bonus design"),
]


# ============================================================================ generated art
def meander(path, width_units=96, s=14, color=(176, 141, 60)):
    """A Greek key (meander) band: spirals hanging from a continuous base line."""
    h_units = 7
    im = Image.new("RGBA", (width_units * s, h_units * s), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    lw = max(2, s // 5)

    def P(x, y):
        return (int(x * s), int((h_units - 1 - y) * s))
    d.line([P(0, 0), P(width_units, 0)], fill=color, width=lw)
    d.line([P(0, 5.5), P(width_units, 5.5)], fill=color, width=lw)
    x0 = 1
    while x0 + 5 <= width_units:
        pts = [(x0, 0), (x0, 4.5), (x0 + 4, 4.5), (x0 + 4, 1.2), (x0 + 1.8, 1.2), (x0 + 1.8, 3), (x0 + 2.8, 3)]
        d.line([P(*p) for p in pts], fill=color, width=lw, joint="curve")
        x0 += 6
    im.save(path)


def workflow(path):
    W, H = 100, 52
    fig = plt.figure(figsize=(16, 16 * H / W))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    navy, gold, terra, cream, teal = "#" + NAVY, "#" + GOLD, "#" + TERRA, "#" + CREAM, "#" + TEAL

    def box(x, y, w, h, title, body, fc=cream, ec=navy, tc=navy):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=2))
        ax.text(x + w / 2, y + h - 2.3, title, ha="center", va="center", fontsize=12.5, fontweight="bold",
                color=tc, family="DejaVu Serif")
        ax.text(x + w / 2, y + (h - 3.5) / 2, body, ha="center", va="center", fontsize=9.6, color="#222222",
                linespacing=1.35)

    def badge(x, y, letter):
        ax.text(x, y, letter, ha="center", va="center", fontsize=15, fontweight="bold", color="white",
                family="DejaVu Serif", bbox=dict(boxstyle="circle,pad=0.35", fc=gold, ec="none"))

    def arr(p, q, rad=0.0):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=20, color=navy, lw=2,
                                     connectionstyle=f"arc3,rad={rad}"))

    # row 1
    box(2, 33, 20, 15, "The story", "Idea 4: “Whose was it?”\nproblem in our own words\nkey idea: claims ≠ conclusions\n(Member 1)")
    box(27, 33, 20, 15, "Client interview", "16 questions, each answer\nturned into an assumption\nand a modelling decision\n(Member 1, whole team)")
    box(52, 33, 20, 15, "E-R model", "14 entities + 3 link tables\n22 relationships\nCrow’s Foot and Chen\n(Member 1, checked by all)")
    box(77, 33, 21, 15, "Logical model", "17 relations in 3NF\nnormalization of two forms\nT-SQL schema + 8 tests\n(Member 5)")
    for b, x in zip("ΑΒΓΔ", (2, 27, 52, 77)):
        badge(x + 1.6, 46.6, b)
    arr((22, 40.5), (27, 40.5))
    arr((47, 40.5), (52, 40.5))
    arr((72, 40.5), (77, 40.5))
    # row 2: parallel parts
    ax.add_patch(FancyBboxPatch((2, 4), 45, 24, boxstyle="round,pad=0,rounding_size=1.2", fc="white", ec=gold,
                                lw=2, ls=(0, (4, 3))))
    ax.text(24.5, 25.8, "Parts built in parallel, each with its own test fixture", ha="center", fontsize=11.5,
            fontweight="bold", color=terra, family="DejaVu Serif")
    parts = [("Objects & loans", "OBJECT, fragments,\nLOCATION, LOAN,\nEXHIBITION\nQ2, Q2b, Q7\n(Member 2)"),
             ("Owners & events", "PARTY, OWNERSHIP_\nPERIOD, EVENT\nsubtypes\nQ1, Q4, Q6, Q8\n(Member 3)"),
             ("Sources & claims", "SOURCE, CLAIM,\nconfidence,\nPERIOD_EVIDENCE\nQ3, Q5, Q9, Q10\n(Member 4)")]
    for i, (t, b) in enumerate(parts):
        box(4 + i * 14.3, 6, 13, 17, t, b, fc=cream)
    badge(4.8, 26.0, "Ε")
    box(52, 13, 20, 15, "Integration", "one dataset, 33 objects,\n38 claims, 26 periods\nqueries, problems log,\ndemo, bonus (Member 6)")
    box(77, 13, 21, 15, "One database", "every script converted\nto SQL Server T-SQL\n30 / 30 checks passed\nfinal submission", fc=navy,
        ec=navy, tc="white")
    ax.texts[-1].set_color("white")
    badge(53.6, 26.6, "Ζ")
    badge(78.6, 26.6, "Η")
    arr((87.5, 33), (47.8, 21), rad=-0.12)
    arr((47, 20.5), (52, 20.5))
    arr((72, 20.5), (77, 20.5))
    ax.text(52, 7.5, "Every arrow is a hand-over: the next step starts from the saved output of the one before.",
            fontsize=10, color="#" + GREY, style="italic")
    fig.savefig(path, dpi=300)
    fig.savefig(Path(path).with_suffix(".svg"))
    plt.close(fig)


# ============================================================================ docx helpers
def rgb(hex_):
    return RGBColor.from_string(hex_)


def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_)
    tcPr.append(sh)


def cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for k, v in (("top", top), ("bottom", bottom), ("start", left), ("end", right)):
        e = OxmlElement(f"w:{k}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tcPr.append(mar)


def table_borders(table, color=GOLD, size=6, inside=True):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        if edge.startswith("inside") and not inside:
            e.set(qn("w:val"), "nil")
        else:
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), str(size))
            e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def no_borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "nil")
        b.append(e)
    tblPr.append(b)


def keep_rows_together(table):
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader")
    trPr.append(e)


def add_runs(p, text, size=None, color=None, italic=False, font=None, bold=False):
    """Add text with **bold** and `code` markup."""
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        r = p.add_run()
        if part.startswith("**"):
            r.text, r.bold = part[2:-2], True
        elif part.startswith("`"):
            r.text = part[1:-1]
            r.font.name = "Consolas"
            r.font.size = Pt((size or 10.5) - 1)
            r.font.color.rgb = rgb(TERRA)
        else:
            r.text = part
            r.bold = bold or None
        if size and not part.startswith("`"):
            r.font.size = Pt(size)
        if color and not part.startswith("`"):
            r.font.color.rgb = rgb(color)
        if italic:
            r.italic = True
        if font and not part.startswith("`"):
            r.font.name = font
    return p


class Report:
    def __init__(self):
        self.d = Document()
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2)
        sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
        st = self.d.styles
        st["Normal"].font.name = BODY_FONT
        st["Normal"].font.size = Pt(10.5)
        st["Normal"].paragraph_format.space_after = Pt(6)
        st["Normal"].paragraph_format.line_spacing = 1.12
        for name, size, color, before, after in (("Heading 1", 22, NAVY, 0, 10), ("Heading 2", 14, TERRA, 14, 6),
                                                 ("Heading 3", 11.5, NAVY, 10, 4)):
            s = st[name]
            s.font.name, s.font.size, s.font.color.rgb, s.font.bold = HEAD_FONT, Pt(size), rgb(color), name != "Heading 1"
            s.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
            s.element.rPr.rFonts.set(qn("w:hAnsiTheme"), "")
            s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(after)
            s.paragraph_format.keep_with_next = True
        self.fig_no = 0
        self.tab_no = 0

    # ---- text
    def p(self, text, size=None, color=None, italic=False, align=None, after=None, font=None, bold=False):
        par = add_runs(self.d.add_paragraph(), text, size, color, italic, font, bold)
        if align:
            par.alignment = align
        if after is not None:
            par.paragraph_format.space_after = Pt(after)
        return par

    def bullets(self, items):
        for it in items:
            par = add_runs(self.d.add_paragraph(style="List Bullet"), it)
            par.paragraph_format.space_after = Pt(3)

    def h2(self, text):
        self.d.add_heading(text, level=2)

    def h3(self, text):
        self.d.add_heading(text, level=3)

    def caption(self, text):
        self.fig_no += 1
        par = self.p(f"Figure {self.fig_no} — {text}", size=9, color=GREY, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                     after=10)
        return par

    def image(self, path, width_cm=17, cap=None):
        par = self.d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = bool(cap)
        par.paragraph_format.space_after = Pt(2)
        par.add_run().add_picture(str(path), width=Cm(width_cm))
        if cap:
            self.caption(cap)

    def callout(self, title, text, fill=CREAM, edge=GOLD):
        t = self.d.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        table_borders(t, edge, 12, inside=False)
        c = t.rows[0].cells[0]
        shade(c, fill)
        cell_margins(c, 140, 140, 200, 200)
        par = c.paragraphs[0]
        add_runs(par, title, size=11, color=TERRA, font=HEAD_FONT, bold=True)
        par.paragraph_format.space_after = Pt(3)
        for line in text if isinstance(text, list) else [text]:
            q = add_runs(c.add_paragraph(), line, size=10)
            q.paragraph_format.space_after = Pt(3)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    def table(self, header, rows, widths, font=9, head_fill=NAVY, zebra=True, bold_first=False):
        t = self.d.add_table(rows=1, cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        table_borders(t, "D8CBA8", 4)
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]
            shade(c, head_fill)
            cell_margins(c)
            add_runs(c.paragraphs[0], h, size=font, color="FFFFFF", bold=True)
        repeat_header(t.rows[0])
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            for i, v in enumerate(row):
                c = cells[i]
                cell_margins(c)
                if zebra and ri % 2:
                    shade(c, "FBF8F1")
                c.paragraphs[0].paragraph_format.space_after = Pt(0)
                add_runs(c.paragraphs[0], str(v), size=font, bold=bold_first and i == 0)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
        keep_rows_together(t)
        sp = self.d.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)
        return t

    def page_break(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---- chapter opener: Greek letter, title, photo, the message of the chapter
    def chapter(self, letter, number, title, img_key, message):
        self.page_break()
        self.d.add_heading(f"{letter}   {title}", level=1)
        band = self.d.add_paragraph()
        band.paragraph_format.space_after = Pt(8)
        band.add_run().add_picture(str(GEN / "meander_thin.png"), width=Cm(17))
        t = self.d.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        no_borders(t)
        left, right = t.rows[0].cells
        left.width, right.width = Cm(7.2), Cm(9.8)
        im = Image.open(IMG / f"{img_key}.jpg")
        ratio = im.height / im.width
        w = 6.6 if ratio <= 1.0 else 6.6 / ratio
        lp = left.paragraphs[0]
        lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        lp.add_run().add_picture(str(IMG / f"{img_key}.jpg"), width=Cm(w))
        cr = CREDITS[img_key]
        q = add_runs(left.add_paragraph(), f"{cr['title'].rsplit('.', 1)[0]} — {cr['artist']}, {cr['license']}, "
                     "via Wikimedia Commons", size=7, color=GREY, italic=True)
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        shade(right, CREAM)
        cell_margins(right, 200, 200, 260, 260)
        right.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        rp = right.paragraphs[0]
        add_runs(rp, letter, size=54, color=GOLD, font=HEAD_FONT, bold=True)
        rp.paragraph_format.space_after = Pt(0)
        add_runs(right.add_paragraph(), f"CHAPTER {number}", size=9, color=GREY, bold=True)
        for i, line in enumerate(message):
            par = add_runs(right.add_paragraph(), line, size=11 if i == 0 else 9.5,
                           color=NAVY if i == 0 else "333333", italic=i == 0, font=HEAD_FONT if i == 0 else None)
            par.paragraph_format.space_after = Pt(6)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    def footer(self):
        sec = self.d.sections[0]
        sec.different_first_page_header_footer = True
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(fp, "Museum Provenance · “Whose Was It?” · Full project report  ·  page ", size=8, color=GREY)
        r = fp.add_run()
        for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
            if kind:
                e = OxmlElement("w:fldChar")
                e.set(qn("w:fldCharType"), kind)
                r._r.append(e)
            else:
                e = OxmlElement("w:instrText")
                e.set(qn("xml:space"), "preserve")
                e.text = text
                r._r.append(e)
        r.font.size = Pt(8)
        r.font.color.rgb = rgb(GREY)

    def toc(self):
        par = self.d.add_paragraph()
        r = par.add_run()
        for kind, text in (("begin", None), (None, 'TOC \\o "1-1" \\h \\z \\u'), ("separate", None)):
            if kind:
                e = OxmlElement("w:fldChar")
                e.set(qn("w:fldCharType"), kind)
                r._r.append(e)
            else:
                e = OxmlElement("w:instrText")
                e.set(qn("xml:space"), "preserve")
                e.text = text
                r._r.append(e)
        r2 = par.add_run("Right-click and choose Update Field to show the table of contents.")
        r2.italic = True
        r3 = par.add_run()
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), "end")
        r3._r.append(e)

    def save(self):
        self.d.save(OUT)


# ============================================================================ content
def build():
    meander(GEN / "meander.png", s=40)
    meander(GEN / "meander_thin.png", width_units=150, s=26)
    workflow(GEN / "workflow.png")
    R = Report()
    d = R.d

    # ---------------------------------------------------------------- cover
    band = d.add_paragraph()
    band.add_run().add_picture(str(GEN / "meander.png"), width=Cm(17))
    R.p("INFORMATION MODELING PROJECT  ·  IDEA 4", size=10, color=GOLD, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
        after=0)
    R.p("Museum Provenance", size=40, color=NAVY, font=HEAD_FONT, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
    R.p("“Whose Was It?”", size=20, color=TERRA, italic=True, font=HEAD_FONT, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    R.p("Full project report — from the idea to the final submission", size=12, color=GREY,
        align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
    pic = d.add_paragraph()
    pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.paragraph_format.space_after = Pt(0)
    pic.add_run().add_picture(str(IMG / "cover.jpg"), height=Cm(9.0))
    cr = CREDITS["cover"]
    R.p(f"Head of the Charioteer of Delphi, Delphi Archaeological Museum — photo {cr['artist']}, {cr['license']}, via Wikimedia Commons",
        size=7.5, color=GREY, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
    t = d.add_table(rows=0, cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(t, GOLD, 4)
    for m, name, role in TEAM:
        cells = t.add_row().cells
        for c in cells:
            cell_margins(c, 50, 50, 110, 110)
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
        shade(cells[0], NAVY)
        add_runs(cells[0].paragraphs[0], m, size=9, color="FFFFFF", bold=True)
        add_runs(cells[1].paragraphs[0], name, size=9.5, color=NAVY, bold=True)
        add_runs(cells[2].paragraphs[0], role, size=8.5)
        for c, w in zip(cells, (2.3, 4.4, 10.3)):
            c.width = Cm(w)
    R.p("", after=2)
    R.p("Database: SQL Server (T-SQL) · verified on SQL Server 2022 · December 2026", size=9, color=GREY,
        align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
    band = d.add_paragraph()
    band.add_run().add_picture(str(GEN / "meander.png"), width=Cm(17))

    # ---------------------------------------------------------------- contents + at a glance
    R.page_break()
    d.add_heading("Contents", level=1)
    R.toc()
    R.p("")
    R.h2("The project at a glance")
    stats = [("17", "tables"), ("22", "relationships"), ("16", "client questions"), ("18", "difficult cases"),
             ("11", "queries"), ("30/30", "checks passed"), ("7", "problems logged"), ("6", "design patterns")]
    t = d.add_table(rows=2, cols=4)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(t, GOLD, 6)
    for i, (n, lab) in enumerate(stats):
        c = t.rows[i // 4].cells[i % 4]
        shade(c, CREAM)
        cell_margins(c, 120, 120, 80, 80)
        par = c.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_after = Pt(0)
        add_runs(par, n, size=24, color=NAVY, font=HEAD_FONT, bold=True)
        q = add_runs(c.add_paragraph(), lab.upper(), size=8, color=TERRA, bold=True)
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.space_after = Pt(0)
    R.p("")
    R.p("How to read this report. Each chapter opens with a Greek letter, a photograph from a Greek collection and "
        "the one idea the chapter proves. The order follows the work itself: the idea, the questions we asked the "
        "client, the diagrams, how the team worked and what each member built, the one common database, the queries, "
        "the bonus system design, the problems we hit, and how to run and check everything.", size=10, color=GREY,
        italic=True)

    # ---------------------------------------------------------------- Α idea
    R.chapter("Α", 1, "The idea: “Whose was it?”", "idea",
              ["A museum must answer who owned each object, and when — without pretending to know more than it does.",
               "Zeus of Otricoli, Vatican Museums: a Roman copy of a lost Greek original. Even the king of the gods "
               "has a provenance: who made him, who owned him, and how he reached the museum."])
    R.h2("The business problem in our own words")
    R.p("A museum looks after about 80,000 objects and wants to know, for each one, who owned it and when. The "
        "history is incomplete and uncertain. A typical object was owned by a family until “about 1920”, sold in "
        "1935 or 1937 (two documents disagree), confiscated, restored three times, lent to six exhibitions, and "
        "broken into pieces, some of which are now in other museums.")
    R.p("Curators write what they find in their own words — “probably”, “c. 1920”, “1935–1937” — and cite archives, "
        "sale catalogues, letters and inventories that contradict each other. Today this knowledge lives on paper "
        "cards and in the heads of a few experts, so it is hard to search and easy to lose.")
    R.callout("The key idea of our model", [
        "We separate **what the sources say** from **what the museum concludes**.",
        "Every statement made by a source is stored as a **CLAIM**, with its confidence and the source’s original "
        "wording. The museum’s current best reconstruction is stored separately as **OWNERSHIP_PERIODs**, and each "
        "period is linked to the claims that support or contradict it through **PERIOD_EVIDENCE**. Contradictions are "
        "kept side by side and found by queries, instead of being hidden or deleted."])
    R.h2("The three questions the database must answer")
    R.table(["Required query", "Question", "Why it is hard"], [
        ["Q1", "Which objects have an ownership gap of more than 5 years between 1933 and 1945?",
         "Gaps are written nowhere; dates are ranges; periods can overlap; some objects have no history at all."],
        ["Q2", "Which objects have parts held by different institutions?",
         "Fragments can be split again (any depth); a holder can be unknown and must not count as an institution."],
        ["Q3", "Which sources contradict each other about who owned an object in the same period?",
         "Vague edges must not create false conflicts; a same-year handover is not a contradiction."]],
        [2.4, 7.2, 7.4], bold_first=True)
    R.h2("The story we model: the Bronze vase")
    R.p("All members built their parts around one shared story so that the pieces would fit. The Bronze vase "
        "(accession CMC-1001) belonged to the **Weber family** until about 1920, passed to **Ludwig Kaufmann**, "
        "was sold in **1935 or 1937** (the Lepke sale catalogue and Kaufmann’s own letter disagree), went to "
        "**Hans Becker**, was **confiscated** by the German Reich in 1938, reached **Galerie Hartmann**, and has "
        "belonged to **City Museum** since 1960. It was restored three times by two conservators, lent to six "
        "exhibitions, and broken into five parts held by three institutions — one part’s whereabouts are unknown.")

    # ---------------------------------------------------------------- Β questions
    R.chapter("Β", 2, "The questions we asked the client", "questions",
              ["Every table and column can be traced back to a question we asked and the answer we assumed.",
               "The National Archaeological Museum in Athens keeps exactly the kind of collection our client "
               "describes: thousands of objects, fragments, loans and long ownership histories."])
    R.p("Before drawing anything we interviewed the client and recorded sixteen questions. Where the answer left room "
        "for interpretation we wrote down our assumption and its effect on the model, so every modelling choice can "
        "be defended by pointing to a question.")
    qs = [
        ("Can one object be owned by two owners at the same time?", "No. Co-owners such as heirs are one FAMILY party.", "OWNERSHIP_PERIOD has exactly one owner."),
        ("How precise are the dates?", "Mostly years, often a range.", "start_from/start_to/end_from/end_to on CLAIM and OWNERSHIP_PERIOD."),
        ("Is a fragment an object in its own right?", "Yes: its own number, holder and history.", "Recursive OBJECT is part of OBJECT."),
        ("Can a fragment be split again?", "Yes, rarely; any depth.", "Q2 uses a recursive query."),
        ("Who can be an owner?", "People, families, dealers, states, museums.", "PARTY with PERSON / INSTITUTION subtypes and a FAMILY type."),
        ("How do curators express confidence?", "Fixed scale plus original wording.", "CLAIM.confidence (4 values) + CLAIM.wording."),
        ("When sources disagree, is there one official version?", "Yes, a best reconstruction — every claim stays.", "CLAIM and OWNERSHIP_PERIOD separate, linked by PERIOD_EVIDENCE."),
        ("Does a loan change ownership?", "No.", "A LOAN never starts or ends an ownership period."),
        ("Can one loan cover several exhibitions?", "Yes (touring show).", "LOAN — EXHIBITION is M:N (LOAN_EXHIBITION)."),
        ("Several conservators per restoration? A studio as conservator?", "Yes to both.", "RESTORATION — CONSERVATOR is M:N; a conservator is a PARTY."),
        ("Where was an object kept?", "Current location and the place of each event.", "LOCATION hierarchy; kept at, takes place at."),
        ("Are prices and insurance values recorded?", "Optional, often unknown.", "Nullable price_amount, currency, insurance_value."),
        ("History of who held each fragment, or only now?", "Only the current holder.", "One holder per OBJECT (a known limit)."),
        ("Is reliability about the source or the statement?", "Both.", "SOURCE.reliability and CLAIM.confidence (used by Q9)."),
        ("A source gives the end of ownership but not the start?", "Normal; unknowns stay empty.", "Nullable year columns; never guessed."),
        ("Record which curator entered a claim?", "Not now.", "Not modelled; a ready surprise-change drill."),
    ]
    R.table(["#", "Question for the client", "Our assumption", "Effect on the model"],
            [[i + 1, *q] for i, q in enumerate(qs)], [0.8, 5.6, 4.9, 5.7], font=8.5)
    R.h2("Difficult cases hidden in the story")
    R.p("The interview also exposed eighteen difficult cases. Each one is handled by the model and proved by at least "
        "one query on the integrated data. A few of them:")
    R.table(["In the story", "Hidden problem", "How the model handles it", "Proved by"], [
        ["“until about 1920”", "The end date is not exact.", "End stored as a range 1915–1925.", "Q1, Q4"],
        ["“sold in 1935 or 1937”", "Two sources, two dates for one sale.", "Each source makes its own CLAIM; both stay.", "Q10, Q3"],
        ["“confiscated”", "Ownership changed without a sale.", "ACQUISITION.method = CONFISCATION.", "Q6"],
        ["a fragment of a fragment", "Parts split again.", "Recursion at any depth (the rim chip).", "Q2"],
        ["two periods overlap", "An overlap must not look like a gap.", "Q1 keeps a running maximum of end years.", "Q1"],
        ["A until 1936, B from 1936", "Same-year handover is no contradiction.", "Q3 compares cores with a strict <.", "Q3"],
        ["object with no history", "Zero periods is itself a gap.", "Q1 reports it as a 12-year gap (the helmet).", "Q1"]],
        [3.4, 4.4, 6.6, 2.6], font=8.5)

    # ---------------------------------------------------------------- Γ diagrams
    R.chapter("Γ", 3, "The diagrams: from story to model", "diagrams",
              ["Fourteen entity classes, three link tables and twenty-two relationships — drawn twice, in two notations.",
               "Like the gold mask from Mycenae, the model is a precise shape pressed from a messy story."])
    R.p("Member 1 drew the conceptual model in Crow’s Foot notation, which maps directly onto foreign keys, and in Chen "
        "notation, which shows each relationship and its cardinality explicitly. Both show the PARTY and EVENT subtype "
        "hierarchies and the two recursive relationships (OBJECT part of OBJECT, LOCATION within LOCATION). The editable "
        "sources are in `02-database-design/er_diagram.drawio` (open at app.diagrams.net).")
    R.image(ROOT / "02-database-design" / "er_diagram_crowsfoot.png", 17, "E-R diagram in Crow’s Foot notation.")
    R.image(ROOT / "02-database-design" / "er_diagram_chen.png", 17, "The same model in Chen notation.")
    R.h2("Entities and link tables")
    R.table(["Group", "Entity classes", "Owned by"], [
        ["Objects and places", "OBJECT (table museum_object), LOCATION", "Member 2"],
        ["Parties", "PARTY ⊇ PERSON, INSTITUTION, CONSERVATOR (FAMILY is a party type)", "Member 3"],
        ["Events", "EVENT ⊇ ACQUISITION, LOAN, RESTORATION; EXHIBITION", "Members 3 and 2"],
        ["Evidence", "SOURCE, CLAIM, OWNERSHIP_PERIOD", "Members 4 and 3"],
        ["Link tables (M:N)", "PERIOD_EVIDENCE (stance), LOAN_EXHIBITION, RESTORATION_CONSERVATOR (role)", "Members 4, 2, 3"]],
        [3.6, 10.0, 3.4], bold_first=True)
    R.h2("Design decisions we can defend")
    R.table(["Decision", "Rejected alternative", "Why"], [
        ["CLAIM separate from OWNERSHIP_PERIOD, linked by PERIOD_EVIDENCE", "One owner column per period",
         "It would force one version and delete the rest; contradictions could not be queried."],
        ["Every start and end is a range of years", "One exact DATE", "“About 1920” cannot be one date without inventing precision."],
        ["PARTY supertype with subtypes", "Separate OWNER, LENDER, BORROWER tables", "The same museum plays every role; “owner” is a role, not a thing."],
        ["Fragments are OBJECT rows with a recursive part-of", "A FRAGMENT table", "Fragments have the same attributes and can be split again."],
        ["Confidence: 4-level scale + original wording", "Free text, or a percentage", "Free text cannot be filtered; a percentage fakes precision."],
        ["The gap is calculated (Q1)", "A stored gap column", "Derived data becomes wrong when a period is corrected."]],
        [5.2, 4.2, 7.6], font=8.5)
    R.h2("Logical model and normalization")
    R.p("Member 5 mapped the conceptual model to **17 relations** in third normal form. Subtypes share their parent’s "
        "key; composite foreign keys such as (event_id, event_type) make a subtype row match its parent’s type, so an "
        "ACQUISITION row can never hang on a RESTORATION event. Two raw forms — the curator’s provenance card and the "
        "exhibition loan sheet — were normalized step by step from UNF to 3NF; the loan sheet is where the team "
        "discovered that one touring loan visits several exhibitions. Details: `02-database-design/logical_model.md` "
        "and `normalization.md`.")

    # ---------------------------------------------------------------- Δ workflow
    R.chapter("Δ", 4, "How we worked: the project workflow", "closing",
              ["Six people, one story, one model — and a hand-over at every step.",
               "A mosaic is many small stones that only make sense together; so is a team project."])
    R.p("The work moved in clear steps. Member 1 fixed the story, interviewed the client and drew the E-R model; "
        "Member 5 turned it into a logical model and a schema. Members 2, 3 and 4 then built their parts in parallel, "
        "each with a small test fixture that proved their own queries. Member 6 merged everything into one dataset and "
        "one demo. In the final integration every script was moved to one common database and re-verified.")
    R.image(GEN / "workflow.png", 15.5, "The project workflow, from the story to the final submission.")
    R.table(["Step", "What happened", "Output that the next step used"], [
        ["Α Story", "Problem in our own words; the claims-vs-conclusions idea", "Shared story (Bronze vase) for every member"],
        ["Β Interview", "16 client questions with assumptions", "Modelling rules (ranges, one owner, fragments …)"],
        ["Γ E-R model", "14 entities, 3 link tables, 22 relationships", "Crow’s Foot + Chen diagrams, DBML, Mermaid"],
        ["Δ Logical model", "17 relations, 3NF, T-SQL DDL, 8 must-fail tests", "`01_schema.sql`, `04_constraint_tests.sql`"],
        ["Ε Parallel parts", "Members 2/3/4 design and test their parts", "Queries Q1–Q10 + Q2b with test fixtures"],
        ["Ζ Integration", "One dataset, query docs, problems log, demo, bonus", "`02_sample_data.sql`, `03_queries.sql`, outputs"],
        ["Η One database", "Every script converted to SQL Server and re-run", "30/30 checks, this report, final submission"]],
        [3.0, 7.2, 6.8], font=8.5, bold_first=True)

    # ---------------------------------------------------------------- Ε members
    R.chapter("Ε", 5, "The six members and their work", "members",
              ["Each member owned a clear part of the model, its queries and its tests.",
               "A Panathenaic prize amphora — the kind of object our Member 2 tracks through loans and exhibitions."])
    members = [
        ("Member 1 — Anthony Hany Hamdy: team lead, story and E-R diagram", [
            "Wrote the business problem in our own words and the key idea (claims vs. conclusions).",
            "Ran the client interview: 16 questions, each turned into an assumption and a modelling decision.",
            "Drew the E-R diagram in Crow’s Foot and Chen (draw.io, PNG, Mermaid, DBML for dbdiagram.io).",
            "Assembled the solution document, the design decisions and the review of all queries.",
            "Prepared a 24-page guide with the presentation script, Q&A and surprise-change drills.",
            "Led the final integration: one common database (SQL Server), re-verification of every part, this report."],
         "Diagrams and guide in `member1/`; the model in `02-database-design/`."),
        ("Member 2 — Doha Mostafa: objects, fragments, locations, loans and exhibitions", [
            "Defined OBJECT with the recursive part-of relationship, the LOCATION hierarchy, LOAN and EXHIBITION.",
            "Wrote Q2 (parts held by different institutions) and Q2b (part detail) with a recursive CTE, and Q7.",
            "Designed the awkward cases: a part with unknown holder, a never-loaned tablet, a touring loan.",
            "Logged the Crow’s Foot notation problem and fixed the diagram."],
         "Tests re-run on SQL Server: same rows as on SQLite (Q2 = the Statue with 3 institutions; the vase "
         "correctly absent)."),
        ("Member 3 — Sondos Ahmed: owners, ownership periods and events", [
            "Built PARTY with PERSON, INSTITUTION and FAMILY, CONSERVATOR, OWNERSHIP_PERIOD and the EVENT subtypes.",
            "Wrote Q1 (ownership gaps 1933–1945), Q4 (full provenance of the vase), Q6 (confiscations), Q8 "
            "(repeated restorations).",
            "Enforced event-subtype totality with triggers and an integrity check."],
         "Tests on SQL Server: **42 of 42 passed**."),
        ("Member 4 — Mohamed Khaled Eissa: sources, claims and uncertainty", [
            "Built SOURCE, CLAIM, the confidence scale, PERIOD_EVIDENCE and the uncertain-date rules (the claim core).",
            "Wrote Q3 (contradicting claims), Q5 (weakly documented periods), Q9 (claims against accepted periods) "
            "and Q10 (two dates for one event).",
            "Found and fixed a real bug: a claim with an unknown start was silently dropped by Q3."],
         "Tests on SQL Server: **21 of 21 passed**, including 12 inserts that must be rejected."),
        ("Member 5 — Youstina Emad: database designer", [
            "Mapped the model to 17 relations in 3NF and normalized two raw forms from UNF to 3NF.",
            "Wrote the complete T-SQL schema with composite foreign keys for subtypes and filtered unique indexes.",
            "Wrote 8 statements that must fail and proved each is rejected by the intended constraint."],
         "Constraint tests: **8 of 8 PASS** on SQL Server 2022."),
        ("Member 6 — Sarah Sayed: data, demo and bonus", [
            "Merged all fixtures into one integrated dataset (33 objects, 38 claims, 26 periods, 36 events).",
            "Documented every query with its result and why it is correct; kept the problems log.",
            "Assembled the final package, the unified 8-slide presentation and the bonus system design."],
         "Integrated database: **30 of 30 checks passed** on SQL Server 2022."),
    ]
    for title, items, result in members:
        R.h2(title)
        R.bullets(items)
        R.p(f"**Result:** {result}", size=10, color=TEAL)

    # ---------------------------------------------------------------- Ζ database
    R.chapter("Ζ", 6, "One common database: SQL Server", "database",
              ["Four dialects became one — and nothing was lost on the way.",
               "The Antikythera mechanism survives only as fragments in drawers: the exact situation that Q2 "
               "and our recursive part-of relationship are built for."])
    R.p("While working in parallel the members tested in four SQL dialects: Member 5’s schema was SQL Server, Members "
        "3 and 4 used PostgreSQL (Member 3 also MariaDB) and Member 2 used SQLite. For the final submission the team "
        "chose **SQL Server** as the one common database: the complete schema was already T-SQL and the lab and demo "
        "machines run SSMS. Every member’s scripts were converted and re-run, and each part gives the same results as "
        "before — so no information was lost.")
    R.h2("Conversion rules")
    R.table(["From (PostgreSQL / MariaDB / SQLite)", "To (SQL Server T-SQL)", "Why"], [
        ["`BOOLEAN`, `TRUE` / `FALSE`", "`BIT`, `1` / `0`", "SQL Server has no BOOLEAN type."],
        ["`event`, `source` as names", "`[event]`, `[source]`", "Reserved words are bracketed."],
        ["`GREATEST` / `LEAST`", "`CASE WHEN … END`", "Works on every SQL Server version, not only 2022."],
        ["`WITH RECURSIVE`", "`WITH`", "T-SQL recursive CTEs have no RECURSIVE keyword."],
        ["`STRING_AGG(x, ', ' ORDER BY k)`", "`STRING_AGG(x, ', ') WITHIN GROUP (ORDER BY k)`", "T-SQL syntax."],
        ["`UNIQUE` on a nullable column", "filtered unique index `WHERE col IS NOT NULL`", "SQL Server allows only one NULL in a UNIQUE column."],
        ["deferred constraint trigger", "`AFTER UPDATE, DELETE` trigger + check query", "T-SQL has no deferred triggers."],
        ["(missing)", "`SET QUOTED_IDENTIFIER ON` at the top of every file", "Filtered indexes need it; sqlcmd has it off by default."]],
        [5.2, 5.6, 6.2], font=8.5)
    R.h2("Verification results")
    R.table(["Part", "What was checked", "Result on SQL Server 2022"], [
        ["Integrated database (final submission)", "17 row counts, Q1–Q10 + Q2b, negative cases, 4 integrity checks, 8 constraint tests", "**30 / 30 checks passed**; every query row identical to the earlier PostgreSQL run"],
        ["Member 2 tests", "Q2, Q2b, Q7, checks, one constraint test", "Same rows as on SQLite"],
        ["Member 3 tests", "7 query checks, 24 gap-logic tests, 11 must-fail cases (incl. the triggers)", "**42 / 42 passed**"],
        ["Member 4 tests", "Q3, Q5, Q9, Q10, integrity checks, 12 must-reject inserts", "**21 / 21 passed**"],
        ["Member 5 / 6 schema", "8 statements that must fail", "**8 / 8 PASS**, test rows rolled back"]],
        [4.4, 7.0, 5.6], font=8.5, bold_first=True)
    R.callout("Two real bugs the first SQL Server run found", [
        "**QUOTED_IDENTIFIER.** The schema had only ever been run in SSMS. Under `sqlcmd` the filtered unique index "
        "failed (error 1934), so every later table was missing. Fix: a `SET QUOTED_IDENTIFIER ON` header in every file "
        "and `sqlcmd -I` in the run scripts.",
        "**NULLs in UNIQUE columns.** PostgreSQL, MariaDB and SQLite allow many NULLs in a UNIQUE column; SQL Server "
        "allows one. Two fragments without an accession number broke the test schemas. Fix: filtered unique indexes."])
    R.h2("Sample data")
    R.table(["Table", "Rows", "Table", "Rows", "Table", "Rows"], [
        ["location", 24, "party", 22, "person", 6], ["institution", 13, "conservator", 4, "museum_object", 33],
        ["source", 15, "event", 36, "acquisition", 15], ["loan", 11, "restoration", 10, "exhibition", 15],
        ["ownership_period", 26, "claim", 38, "period_evidence", 29],
        ["loan_exhibition", 14, "restoration_conservator", 12, "", ""]], [3.6, 1.6, 4.2, 1.6, 4.0, 2.0], font=8.5)

    # ---------------------------------------------------------------- Η queries
    R.chapter("Η", 7, "The queries and what they prove", "kouros",
              ["Ten queries plus a detail list — and every number quoted here comes from a saved run.",
               "A kouros torso: incomplete, yet it still tells its story. Our queries work the same way with "
               "incomplete histories."])
    R.table(["Query", "Question", "Rows", "What the result shows"], [
        ["Q1 ★", "Ownership gaps > 5 years, 1933–1945", 4, "drawing 12 y, helmet 12 y, panel 7 y, vase 6 y; gold pendant absent (overlapping periods)"],
        ["Q2 ★", "Parts held by different institutions", 3, "vase 5 parts / 3 institutions, chest 2/2, statue 4/3; silver bowl absent"],
        ["Q2b", "Every part of each Q2 object with its holder", 11, "includes two parts whose holder is unknown (NULL)"],
        ["Q3 ★", "Claims that contradict each other", 6, "includes claim 12 vs claim 5; the same-year handover is absent"],
        ["Q4", "Full provenance of the Bronze vase", 6, "Weber family → City Museum, with supporting and contradicting claims"],
        ["Q5", "Weakly documented periods", 3, "periods 3 (Becker), 5 (Hartmann), 17 (Anna Weber)"],
        ["Q6", "Confiscated objects", 2, "vase from Becker, pendant from Kaufmann; both at City Museum now"],
        ["Q7", "Loans and exhibitions per object", 33, "vase 4 loans / 6 exhibitions; never-loaned tablet 0/0"],
        ["Q8", "Restored more than once", 1, "vase: 3 restorations, 2 conservators"],
        ["Q9", "Claims against accepted periods", 2, "claim 2 (MEDIUM) before claim 12 (LOW)"],
        ["Q10", "Two dates for one event", 1, "vase sale 1935 vs 1937; overlapping claim 16 absent"]],
        [1.6, 4.6, 1.2, 9.6], font=8.5, bold_first=True)
    R.p("★ = required by the brief. Watching what does **not** appear is as important as what appears: each query has "
        "a near-miss row in the data that must stay out, and the verification script checks it.", size=9, color=GREY,
        italic=True)
    R.h2("Example: the history of the Bronze vase (Q4)")
    R.table(["Period", "Owner", "Start", "End", "Ongoing", "Certainty", "Supported by", "Contradicted by"], [
        [1, "Weber family", "?", "1915–1925", 0, "PROBABLE", "#11 Weber inventory (CERTAIN)", "—"],
        [2, "Ludwig Kaufmann", "1935–1937", "1937", 0, "POSSIBLE", "#1 Lepke sale catalogue (PROBABLE)", "#2 Kaufmann letter (POSSIBLE)"],
        [3, "Hans Becker", "1937", "1938", 0, "PROBABLE", "#2 Kaufmann letter (POSSIBLE)", "—"],
        [4, "German Reich", "1938", "1939", 0, "CERTAIN", "#3 State inventory (CERTAIN)", "—"],
        [5, "Galerie Hartmann", "1952", "1960", 0, "DOUBTFUL", "#13 interview; #35 invoice copy", "—"],
        [6, "City Museum", "1960", "—", 1, "CERTAIN", "#18 accession register (CERTAIN)", "—"]],
        [1.2, 2.6, 1.7, 1.7, 1.4, 1.8, 3.6, 3.0], font=7.8)
    R.p("Period 2 is both supported and contradicted — exactly the uncertainty the model is built to keep visible.")

    # ---------------------------------------------------------------- Θ bonus
    R.chapter("Θ", 8, "The bonus: designing the real system", "bonus",
              ["Five extra marks for turning the database into a real application — linked to our story, not generic.",
               "The Winged Victory of Samothrace: the bonus is the victory lap, earned only after the core is complete."])
    R.h2("What the bonus PDF asks for")
    R.p("The bonus is optional and worth **5 marks on top of the 15 of the core project** (maximum 20). The team must "
        "design the architecture of all the services our idea needs, as if the database were going to become a real "
        "application, in a **system design document of at most 8 pages**. Every service and every design pattern must "
        "be linked to our story and to the entities and tables of our E-R model. Three rules apply: (1) **core first** — "
        "the bonus counts only if the core design is complete; (2) **no generic design** — services and patterns that "
        "do not mention our idea get no marks; (3) **everything must be explained** — any member may be asked about "
        "any part.")
    R.table(["Requirement", "What it means", "Marks"], [
        ["1. Services", "4–7 services split by business area (not one per table); each with a one-sentence "
         "responsibility, its tables and main operations; every table owned by exactly one service, shown in a table.", "1.5"],
        ["2. Architecture diagram", "Clients (web, mobile, admin), API gateway, every service and its datastore, "
         "message broker, caches, external systems; sync and async drawn differently; every arrow labelled.", "1"],
        ["3. Communication", "Pick one query that needs two services and explain how it is answered (call or copy; "
         "which services talk directly and which send events).", "(with 2)"],
        ["4. Design patterns", "At least 4: at least 1 architectural and at least 2 object-oriented, each with the "
         "problem it solves in our story, where it lives, and a small class diagram.", "1.5"],
        ["5. Critical flow", "Sequence diagram of our idea’s critical flow — Idea 4: “add a new ownership claim from "
         "a source to an object’s history” — including what happens if a service is down.", "0.5"],
        ["6. Security", "User roles, what each can see or do, and where the system checks it.", "—"],
        ["Defence", "Any member can explain any service or pattern at the discussion.", "0.5"]],
        [3.4, 12.0, 1.6], font=8.5, bold_first=True)
    R.h2("How we answered each requirement")
    R.table(["Requirement", "Our answer", "Where"], [
        ["Services", "Five services: Collection Catalog (museum_object, location), Parties & Ownership (party, person, "
         "institution, conservator, ownership_period), Events & Conservation (event, acquisition, restoration, "
         "restoration_conservator), Exhibitions & Loans (exhibition, loan, loan_exhibition), Provenance Evidence "
         "(source, claim, period_evidence). All 17 tables owned once.", "Bonus §1, tables 1–2"],
        ["Architecture", "Four clients → API gateway (OIDC, routing, rate limit, Redis cache) → five services, each with "
         "its own SQL Server database; message broker for six domain events; object storage, e-mail, maps, audit log. "
         "No payment system — nothing is sold in this story.", "Bonus §2, Figure 1"],
        ["Communication", "Q2 needs Catalog (fragment tree, holder ids) and Parties & Ownership (institution names): "
         "Catalog runs the recursive query, the gateway resolves names in one batch call and merges; the portal also "
         "keeps a small read model refreshed by InstitutionRenamed events.", "Bonus §3"],
        ["Patterns", "Architectural: API Gateway, Database per Service, Publish–Subscribe. Object-oriented: Composite "
         "(fragment trees), Strategy (definite vs. possible gaps), State (claim review that never deletes a claim).",
         "Bonus §4, Figure 2"],
        ["Critical flow", "17-step sequence: the curator posts a claim; Evidence checks the object (Catalog) and the "
         "owner and periods (Ownership), checks overlaps, saves claim + evidence + outbox row in one transaction, then "
         "publishes ClaimAdded. Failure cases A/B/C: fail closed, clean 503, or outbox retry with idempotency.",
         "Bonus §5, Figure 3"],
        ["Security", "Eight roles from public visitor to auditor; authentication at the gateway, authorization again in "
         "each service with field-level filtering (prices, insurance values, exact locations).", "Bonus §6"]],
        [2.8, 11.4, 2.8], font=8.5, bold_first=True)
    bonus = ROOT / "05-bonus-system-design" / "diagrams"
    R.image(bonus / "architecture.png", 17, "Bonus architecture: services, their SQL Server databases, broker and "
            "external systems (solid = synchronous, dashed = asynchronous).")
    R.image(bonus / "patterns.png", 17, "The six design patterns, with UML class diagrams for the three object-oriented ones.")
    R.image(bonus / "sequence.png", 15.5, "Critical flow: adding a new ownership claim, and what happens if a service is down.")
    R.callout("How we made the bonus — and how to defend it", [
        "We started from the 17 tables and grouped them by **who changes them and how often**: evidence arrives daily, "
        "exhibitions are seasonal, the catalogue is stable. That gave five services, each owning whole tables.",
        "Every pattern answers a problem from our story: fragments of fragments (Composite), two honest meanings of a "
        "gap (Strategy), a claim that must never be deleted (State), a new claim that many parts must react to "
        "without making the curator wait (Publish–Subscribe).",
        "In the final integration the design was updated to SQL Server (one database per service) and the three "
        "diagrams were redrawn so that no label overlaps and the object-oriented patterns show real class diagrams. "
        "The document is 6 pages, within the 8-page limit.",
        "Defence test: point at Figure 1 and say which service owns a given table, whether an arrow waits for an "
        "answer, and what happens in the critical flow if that service is down."])

    # ---------------------------------------------------------------- Ι problems
    R.chapter("Ι", 9, "Problems we faced", "problems",
              ["Seven real problems, each with what went wrong, why, how we fixed it and what we learned.",
               "Aphrodite, Pan and Eros: three figures, one sculpture — like three members’ fixtures that had to "
               "become one dataset."])
    R.table(["#", "Problem", "Why", "Fix", "Lesson"], [
        [1, "Crow’s Foot diagram drawn without the notation", "AI-generated figure; text checked more than drawing",
         "Redrawn with real symbols, legend, no crossing lines", "Read a diagram in its own notation, end by end"],
        [2, "Every member tested on a different dialect", "No early DBMS decision; nobody owned the seam",
         "One dataset; then one DBMS (SQL Server) for every script", "Decide the DBMS in week 1; integration needs an owner"],
        [3, "Plan numbers did not match executed results", "Plan written on older data; a real bug fix changed Q3",
         "Only saved output is quoted", "If a number is not in a saved file, it is a guess"],
        [4, "Two “vases” with opposite test roles", "Fixtures reused natural names", "Renumbered and renamed Member 2’s vase",
         "Identity is part of the test"],
        [5, "No SQL Server to verify the T-SQL (closed)", "Integration machine had none", "Full run on SQL Server 2022: 30/30",
         "Run the exact version you will demo"],
        [6, "Schema failed under sqlcmd", "Filtered index needs QUOTED_IDENTIFIER; sqlcmd has it off",
         "SET header in every file + sqlcmd -I", "Test with the exact tool"],
        [7, "UNIQUE on a nullable column", "SQL Server allows only one NULL", "Filtered unique indexes",
         "A constraint can change meaning between DBMSs"]],
        [0.7, 3.8, 4.1, 4.4, 4.0], font=8)

    # ---------------------------------------------------------------- Κ finish
    R.chapter("Κ", 10, "Running it, the submission and what we learned", "parthenon2",
              ["Everything in this report can be reproduced with one command.",
               "The Parthenon: a structure that lasts because every part carries its share of the load."])
    R.h2("Run and check everything")
    R.p("On any machine with SQL Server (Express is enough) and SSMS, open and execute in order "
        "`02-database-design/01_schema.sql`, `04-data-and-queries/02_sample_data.sql`, `04-data-and-queries/03_queries.sql` "
        "and `02-database-design/04_constraint_tests.sql`. Or, from the `final-submission` folder:")
    R.table(["Command", "What it does"], [
        ["`.\\run_demo.ps1`", "Creates MuseumProvenanceDB if needed and runs the four files with sqlcmd"],
        ["`python verification\\run_sqlserver.py`", "Runs everything and checks 30 items; prints ALL 30 CHECKS PASSED"],
        ["`python tools/run_tests.py` (member folders)", "Re-runs each member’s own test fixture on SQL Server"]],
        [6.6, 10.4], font=8.5)
    R.h2("What is in the final submission")
    R.table(["Folder", "Deliverable"], [
        ["`01-solution-document/`", "Solution document (DOCX + PDF)"],
        ["`02-database-design/`", "E-R diagrams, logical model, normalization, schema, constraint tests"],
        ["`03-problems-log/`", "Seven problems: what, why, fix, lesson"],
        ["`04-data-and-queries/`", "Sample data, Q1–Q10 + Q2b, saved outputs, query documentation"],
        ["`05-bonus-system-design/`", "Bonus system design (DOCX + PDF) and its three diagrams"],
        ["`06-project-report/`", "This report (DOCX + PDF), its photos and credits"],
        ["`presentation/`", "Unified 8-slide presentation with speaker notes"],
        ["`verification/`, `run_demo.*`", "Automatic checker and one-command run scripts"]], [5.6, 11.4], font=8.5)
    R.h2("Known limits")
    R.bullets([
        "Only the current holder and location are stored — no custody history (a ready extension).",
        "Two ownership periods of one object may overlap on purpose; Q1 copes with overlaps instead of forbidding them.",
        "Q3 reports definite contradictions only; two open-ended current owners are not compared.",
        "SQL stops an object being its own part, but not a longer cycle (A in B, B in A)."])
    R.h2("What we learned")
    R.bullets([
        "Keep evidence and conclusions apart, and uncertainty becomes something you can query instead of something you hide.",
        "A part that passes its own tests is not the project working: integration needs an owner, a date and one database.",
        "Quote only numbers that come from a saved run, and run the exact version — and the exact tool — you will demo."])

    # ---------------------------------------------------------------- credits
    R.page_break()
    d.add_heading("Image credits", level=2)
    R.p("All photographs come from Wikimedia Commons and are used under the licence shown. CC BY-SA images are "
        "unchanged apart from resizing.", size=9)
    R.table(["Chapter", "Image", "Author", "Licence"], [
        [k, c["title"].rsplit(".", 1)[0], c["artist"], c["license"]] for k, c in CREDITS.items()],
        [2.2, 7.4, 5.0, 2.4], font=7.5)
    R.p("Diagrams: drawn by the team (E-R diagrams, Member 1; bonus diagrams and workflow figure, generated with "
        "Python/matplotlib). AI tools were used as drafting and review aids; every design decision and every number "
        "was checked against the model and the saved outputs.", size=8.5, color=GREY, italic=True)
    R.footer()
    R.save()
    # every diagram gets its vector (SVG) version, and Word may not compress pictures
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from sharpen_docx import sharpen
    er, bonus = ROOT / "02-database-design", ROOT / "05-bonus-system-design" / "diagrams"
    pairs = [(GEN / "workflow.png", GEN / "workflow.svg")]
    pairs += [(er / f"{n}.png", er / f"{n}.svg") for n in ("er_diagram_crowsfoot", "er_diagram_chen")]
    pairs += [(bonus / f"{n}.png", bonus / f"{n}.svg") for n in ("architecture", "patterns", "sequence")]
    n = sharpen(OUT, [(None, png, svg) for png, svg in pairs])
    print("wrote", OUT, "-", n, "diagrams in vector form")


if __name__ == "__main__":
    build()
