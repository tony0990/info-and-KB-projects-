#!/usr/bin/env python3
"""Build the PowerPoint version of the project report (Museum_Provenance_Project_Report.pptx).

Same story and order as the Word report: the idea, the client questions, the diagrams, the workflow, the members,
the one common database, the queries, the bonus, the problems, and how to run it. Every slide carries a Greek
photograph strip with its chapter letter; diagrams are embedded as vector SVG (with a PNG fallback).
Run: python build_deck.py   (needs python-pptx and Pillow; run build_report.py first for generated/ images)
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
IMG, GEN = HERE / "images", HERE / "generated"
STRIPS = GEN / "slides"
OUT = HERE / "Museum_Provenance_Project_Report_Slides.pptx"
CREDITS = {c["key"]: c for c in json.load(open(IMG / "credits.json", encoding="utf-8"))}

NAVY, GOLD, TERRA, CREAM, GREY, TEAL = "1F3A5F", "B08D3C", "A8462B", "F6F1E7", "5B6B7B", "1A7F8A"
INK, WHITE, PALE_TEAL = "2B2B2B", "FFFFFF", "E4F1F2"
HEAD, BODY, MONO = "Georgia", "Calibri", "Consolas"

SW, SH = 13.333, 7.5          # slide size (inches)
STRIP_W = 2.35                # photo strip on the left
X0, XR = 2.75, 12.9           # content area left / right edge
CW = XR - X0

# chapter letter, number, title, photo key, horizontal focus of the strip crop
CHAPTERS = {
    "Α": (1, "The idea", "idea", 0.50),
    "Β": (2, "The client questions", "questions", 0.50),
    "Γ": (3, "The diagrams", "diagrams", 0.50),
    "Δ": (4, "How we worked", "closing", 0.50),
    "Ε": (5, "The six members", "members", 0.48),
    "Ζ": (6, "One common database", "database", 0.45),
    "Η": (7, "The queries", "kouros", 0.45),
    "Θ": (8, "The bonus", "bonus", 0.42),
    "Ι": (9, "Problems we faced", "problems", 0.42),
    "Κ": (10, "Running it", "parthenon2", 0.62),
}


def rgb(h):
    return RGBColor.from_string(h)


# ============================================================================ images
def crop_to(src, dst, aspect, fx=0.5, fy=0.5, max_h=1500):
    """Crop src to width/height = aspect around the focus point (fx, fy) and save as JPEG."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w / h > aspect:
        nw = int(h * aspect)
        x = int(min(max(fx * w - nw / 2, 0), w - nw))
        im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / aspect)
        y = int(min(max(fy * h - nh / 2, 0), h - nh))
        im = im.crop((0, y, w, y + nh))
    if im.height > max_h:
        im = im.resize((int(max_h * im.width / im.height), max_h), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, quality=88, optimize=True)
    return dst


# ============================================================================ drawing helpers
MD = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def runs(p, text, size, color=INK, font=BODY, bold=False, italic=False):
    """Add text to paragraph p; **bold** and `code` are understood."""
    for part in MD.split(str(text)):
        if not part:
            continue
        r = p.add_run()
        f = r.font
        f.size, f.name, f.bold, f.italic = Pt(size), font, bold, italic
        f.color.rgb = rgb(color)
        if part.startswith("**") and part.endswith("**"):
            r.text, f.bold = part[2:-2], True
        elif part.startswith("`") and part.endswith("`"):
            r.text, f.name = part[1:-1], MONO
            f.color.rgb = rgb(TERRA)
            f.size = Pt(size * 0.92)
        else:
            r.text = part
    return p


def textbox(s, x, y, w, h, paras, size=14, color=INK, font=BODY, bold=False, italic=False, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP, after=6, bullet=False, line=1.05):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for i, t in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(after)
        p.line_spacing = line
        if bullet:
            runs(p, "▪  ", size, GOLD, BODY, True)
        runs(p, t, size, color, font, bold, italic)
    return tb


def rect(s, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE, alpha=None, line_w=1.0):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
        if alpha is not None:
            clr = sh.fill._xPr.find(qn("a:solidFill"))[0]
            clr.append(clr.makeelement(qn("a:alpha"), {"val": str(int(alpha * 100000))}))
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(line_w)
    else:
        sh.line.fill.background()
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = 0.06
    return sh


def picture_fit(s, path, x, y, w, h, align="center"):
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2 if align == "center" else x
    return s.shapes.add_picture(str(path), Inches(px), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def card(s, x, y, w, h, title, body, fill=CREAM, edge=GOLD, title_color=TERRA, size=12.5, bullet=False):
    rect(s, x, y, w, h, fill, edge, MSO_SHAPE.ROUNDED_RECTANGLE)
    textbox(s, x + 0.2, y + 0.14, w - 0.4, 0.4, title, 14, title_color, HEAD, True)
    textbox(s, x + 0.2, y + 0.56, w - 0.4, h - 0.7, body, size, INK, after=5 if size < 15 else 14, bullet=bullet)


def table(s, x, y, w, header, rows, widths, size=11, bold_first=False, row_h=0.34, head_size=None):
    nr, nc = len(rows) + 1, len(header)
    gf = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    t = gf.table
    t.first_row, t.horz_banding = True, False
    total = sum(widths)
    for i, cw in enumerate(widths):
        t.columns[i].width = Inches(w * cw / total)
    for r in range(nr):
        t.rows[r].height = Inches(row_h)
        for c in range(nc):
            cell = t.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.035)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = rgb(NAVY)
                runs(cell.text_frame.paragraphs[0], header[c], head_size or size, WHITE, BODY, True)
            else:
                cell.fill.fore_color.rgb = rgb(CREAM if r % 2 == 0 else WHITE)
                runs(cell.text_frame.paragraphs[0], rows[r - 1][c], size,
                     NAVY if (bold_first and c == 0) else INK, BODY, bold_first and c == 0)
    return gf


# ============================================================================ slide frames
class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(SW), Inches(SH)
        self.blank = self.prs.slide_layouts[6]
        self.slides = []

    def new(self, notes=""):
        s = self.prs.slides.add_slide(self.blank)
        if notes:
            s.notes_slide.notes_text_frame.text = notes
        self.slides.append(s)
        return s

    def strip(self, s, key, fx, letter=None, label=None):
        path = crop_to(IMG / f"{key}.jpg", STRIPS / f"{key}_strip.jpg", STRIP_W / SH, fx)
        s.shapes.add_picture(str(path), 0, 0, Inches(STRIP_W), Inches(SH))
        rect(s, 0, 5.05, STRIP_W, SH - 5.05, NAVY, alpha=0.86)
        rect(s, STRIP_W, 0, 0.05, SH, GOLD)
        if letter:
            textbox(s, 0, 5.15, STRIP_W, 1.05, letter, 60, GOLD, HEAD, True, align=PP_ALIGN.CENTER)
        textbox(s, 0.15, 6.3, STRIP_W - 0.3, 0.5, label or "", 10.5, WHITE, BODY, True, align=PP_ALIGN.CENTER,
                after=0)
        cr = CREDITS[key]
        textbox(s, 0.12, 7.0, STRIP_W - 0.24, 0.4, f"Photo: {cr['artist'][:38]} · {cr['license']}", 7, "D9D2C3",
                align=PP_ALIGN.CENTER, after=0)

    def frame(self, letter, title, notes="", kicker=None):
        s = self.new(notes)
        num, name, key, fx = CHAPTERS[letter]
        self.strip(s, key, fx, letter, f"CHAPTER {num}\n{name.upper()}")
        textbox(s, X0, 0.34, CW, 0.3, kicker or f"{letter}  ·  {name.upper()}", 11, GOLD, BODY, True, after=0)
        textbox(s, X0, 0.6, CW, 0.7, title, 28, NAVY, HEAD, True, after=0)
        rect(s, X0, 1.32, 1.4, 0.05, GOLD)
        self.footer(s)
        return s

    def footer(self, s, light=False):
        c = "C9CED6" if light else "8A94A0"
        textbox(s, X0, 7.08, 7, 0.25, "Museum Provenance  ·  “Whose Was It?”  ·  Full project report", 9, c, after=0)
        s._page_box = textbox(s, XR - 1.2, 7.08, 1.2, 0.25, "", 9, c, align=PP_ALIGN.RIGHT, after=0)

    def number_pages(self):
        n = len(self.slides)
        for i, s in enumerate(self.slides, 1):
            box = getattr(s, "_page_box", None)
            if box is not None:
                runs(box.text_frame.paragraphs[0], f"{i} / {n}", 9, "8A94A0")


# ============================================================================ content
TEAM = [("Member 1", "Anthony Hany Hamdy", "team lead · story · E-R diagram · integration"),
        ("Member 2", "Doha Mostafa", "objects · fragments · loans · exhibitions"),
        ("Member 3", "Sondos Ahmed", "owners · ownership periods · events"),
        ("Member 4", "Mohamed Khaled Eissa", "sources · claims · uncertainty"),
        ("Member 5", "Youstina Emad", "logical model · normalization · schema"),
        ("Member 6", "Sarah Sayed", "integrated data · demo · bonus design")]


def build():
    D = Deck()

    # ---------------------------------------------------------------- 1 title
    s = D.new("Open with the question in the title: for every object, whose was it, and when? "
              "This deck follows the full written report chapter by chapter.")
    rect(s, 0, 0, SW, SH, NAVY)
    panel_x = 7.45
    cover = crop_to(IMG / "cover.jpg", STRIPS / "cover_panel.jpg", (SW - panel_x) / SH, 0.5, 0.45, 1600)
    s.shapes.add_picture(str(cover), Inches(panel_x), 0, Inches(SW - panel_x), Inches(SH))
    rect(s, panel_x - 0.06, 0, 0.06, SH, GOLD)
    band = GEN / "meander_thin.png"
    rect(s, 0.6, 0.62, 6.2, 0.04, GOLD)
    textbox(s, 0.6, 1.05, 6.4, 0.3, "INFORMATION MODELING PROJECT  ·  IDEA 4", 12, GOLD, BODY, True)
    textbox(s, 0.6, 1.4, 6.7, 0.9, "Museum Provenance", 38, WHITE, HEAD, True, after=0)
    textbox(s, 0.6, 2.35, 6.4, 0.6, "“Whose Was It?”", 26, "E3C887", HEAD, italic=True, after=0)
    textbox(s, 0.6, 3.0, 6.4, 0.4, "Full project report — from the idea to the final submission", 15, "C9CED6")
    y = 3.62
    for m, name, role in TEAM:
        tb = textbox(s, 0.6, y, 6.6, 0.42, "", 13, WHITE, after=0)
        p = tb.text_frame.paragraphs[0]
        runs(p, f"{m}   ", 11, GOLD, BODY, True)
        runs(p, name, 14, WHITE, BODY, True)
        runs(p, f"   {role}", 10.5, "AEB8C4")
        y += 0.42
    textbox(s, 0.6, 6.33, 6.4, 0.3, "Database: SQL Server (T-SQL) · verified on SQL Server 2022 · December 2026", 11,
            "AEB8C4")
    rect(s, 0.6, 6.85, 6.2, 0.04, GOLD)
    cr = CREDITS["cover"]
    textbox(s, panel_x + 0.2, 7.12, SW - panel_x - 0.4, 0.3,
            f"Head of the Charioteer of Delphi · photo {cr['artist']} · {cr['license']}", 8, "D9D2C3",
            align=PP_ALIGN.RIGHT, after=0)

    # ---------------------------------------------------------------- 2 at a glance + roadmap
    s = D.new("The numbers on the left are all from saved runs. The right side is the route of the talk: ten "
              "chapters, each opening with a Greek letter and a photograph from a Greek collection.")
    D.strip(s, "parthenon2", 0.62, "Ω", "AT A GLANCE")
    textbox(s, X0, 0.34, CW, 0.3, "THE PROJECT AT A GLANCE", 11, GOLD, BODY, True, after=0)
    textbox(s, X0, 0.6, CW, 0.7, "Seventeen tables, one story, one database", 28, NAVY, HEAD, True, after=0)
    rect(s, X0, 1.32, 1.4, 0.05, GOLD)
    D.footer(s)
    stats = [("17", "tables"), ("22", "relationships"), ("16", "client questions"), ("18", "difficult cases"),
             ("11", "queries"), ("30/30", "checks passed"), ("7", "problems logged"), ("6", "design patterns")]
    cw_, ch_, g = 1.22, 1.3, 0.13
    for i, (n, lab) in enumerate(stats):
        x, y = X0 + (i % 4) * (cw_ + g), 1.75 + (i // 4) * (ch_ + g)
        rect(s, x, y, cw_, ch_, CREAM, GOLD, MSO_SHAPE.ROUNDED_RECTANGLE)
        textbox(s, x, y + 0.2, cw_, 0.55, n, 28, NAVY, HEAD, True, align=PP_ALIGN.CENTER, after=0)
        textbox(s, x + 0.05, y + 0.8, cw_ - 0.1, 0.4, lab.upper(), 9, TERRA, BODY, True, align=PP_ALIGN.CENTER,
                after=0)
    card(s, X0, 4.65, 4 * cw_ + 3 * g, 2.15, "The key idea in one sentence",
         ["We keep **what the sources say** (CLAIM) apart from **what the museum concludes** (OWNERSHIP_PERIOD), "
          "linked by PERIOD_EVIDENCE — so contradictions stay visible and can be queried."], size=13)
    rx = X0 + 4 * (cw_ + g) + 0.35
    textbox(s, rx, 1.62, XR - rx, 0.35, "The route of this deck", 15, TERRA, HEAD, True)
    y = 2.05
    for letter, (num, name, _, _) in CHAPTERS.items():
        tb = textbox(s, rx, y, XR - rx, 0.45, "", 14, after=0)
        p = tb.text_frame.paragraphs[0]
        runs(p, f"{letter}   ", 18, GOLD, HEAD, True)
        runs(p, name, 14.5, NAVY, BODY, True)
        y += 0.475

    # ---------------------------------------------------------------- Α idea
    s = D.frame("Α", "Whose was it — and how sure are we?",
                "Say the problem in our own words, then the key idea: two separate things, sources' claims and "
                "the museum's conclusion, linked by evidence with a stance.")
    textbox(s, X0, 1.65, 5.55, 3.6, [
        "A museum looks after about **80,000 objects** and must say, for each one, **who owned it and when**.",
        "The history is incomplete and uncertain: owned by a family until “about 1920”, sold in **1935 or 1937** "
        "(two documents disagree), confiscated, restored three times, lent to six exhibitions, broken into pieces "
        "now held by other museums.",
        "Today this knowledge lives on paper cards and in a few experts’ heads — hard to search, easy to lose."],
        14.5, after=10, bullet=True)
    rx, rw = 8.65, 4.25
    rect(s, rx, 1.65, rw, 1.45, CREAM, GOLD, MSO_SHAPE.ROUNDED_RECTANGLE)
    textbox(s, rx + 0.2, 1.75, rw - 0.4, 0.35, "CLAIM", 16, TERRA, HEAD, True, align=PP_ALIGN.CENTER)
    textbox(s, rx + 0.2, 2.15, rw - 0.4, 0.9, "What one source says — with its confidence and the source’s exact "
            "wording. Never overwritten.", 12.5, align=PP_ALIGN.CENTER)
    textbox(s, rx, 3.2, rw, 0.5, "▼  PERIOD_EVIDENCE  (supports / contradicts)  ▼", 11.5, NAVY, BODY, True,
            align=PP_ALIGN.CENTER)
    rect(s, rx, 3.72, rw, 1.45, PALE_TEAL, TEAL, MSO_SHAPE.ROUNDED_RECTANGLE)
    textbox(s, rx + 0.2, 3.82, rw - 0.4, 0.35, "OWNERSHIP_PERIOD", 16, TEAL, HEAD, True, align=PP_ALIGN.CENTER)
    textbox(s, rx + 0.2, 4.22, rw - 0.4, 0.9, "The museum’s best reconstruction today: one owner, a range of "
            "years, a certainty level.", 12.5, align=PP_ALIGN.CENTER)
    rect(s, X0, 5.55, CW, 1.25, NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    textbox(s, X0 + 0.3, 5.7, CW - 0.6, 1.0, [
        "**The key idea:** separate what the sources say from what the museum concludes.",
        "Contradictions are kept side by side and found by queries — instead of being hidden or deleted."],
        15, WHITE, after=4)

    s = D.frame("Α", "One shared story: the Bronze vase",
                "Every member built their part around this one object, so the parts would fit. Walk the chain left "
                "to right, then show which required question each difficulty feeds.")
    chain = [("Weber family", "until c. 1920"), ("Ludwig Kaufmann", "sold 1935 or 1937?"), ("Hans Becker", "1937–1938"),
             ("German Reich", "confiscated 1938"), ("Galerie Hartmann", "1952–1960"), ("City Museum", "since 1960")]
    bw, gap = 1.5, (CW - 6 * 1.5) / 5
    for i, (who, when) in enumerate(chain):
        x = X0 + i * (bw + gap)
        fill, edge = (PALE_TEAL, TEAL) if i == 5 else ((("FBE9E4", TERRA) if i in (1, 3) else (CREAM, GOLD)))
        rect(s, x, 1.65, bw, 1.0, fill, edge, MSO_SHAPE.ROUNDED_RECTANGLE)
        textbox(s, x + 0.06, 1.75, bw - 0.12, 0.45, who, 12.5, NAVY, BODY, True, align=PP_ALIGN.CENTER, after=0)
        textbox(s, x + 0.06, 2.2, bw - 0.12, 0.35, when, 10.5, GREY, italic=True, align=PP_ALIGN.CENTER, after=0)
        if i < 5:
            textbox(s, x + bw, 1.95, gap, 0.4, "→", 18, GOLD, BODY, True, align=PP_ALIGN.CENTER, after=0)
    textbox(s, X0, 2.85, CW, 0.7, "Restored three times by two conservators · lent to six exhibitions · broken into "
            "five parts held by three institutions — one part’s whereabouts unknown.", 13, GREY, italic=True)
    table(s, X0, 3.55, CW, ["Required query", "Question", "Why it is hard"], [
        ["Q1", "Which objects have an ownership gap of more than 5 years between 1933 and 1945?",
         "Gaps are written nowhere; dates are ranges; periods can overlap; some objects have no history at all."],
        ["Q2", "Which objects have parts held by different institutions?",
         "Fragments can be split again (any depth); an unknown holder must not count as an institution."],
        ["Q3", "Which sources contradict each other about who owned an object in the same period?",
         "Vague edges must not create false conflicts; a same-year handover is not a contradiction."]],
        [1.5, 4.4, 4.3], size=12.5, bold_first=True, row_h=0.5)

    # ---------------------------------------------------------------- Β questions
    qs = [
        ("Can one object have two owners at once?", "No — heirs are one FAMILY party.", "Exactly one owner per OWNERSHIP_PERIOD."),
        ("How precise are the dates?", "Mostly years, often a range.", "start_from/to and end_from/to columns."),
        ("Is a fragment an object in its own right?", "Yes: own number, holder, history.", "Recursive OBJECT part-of OBJECT."),
        ("Can a fragment be split again?", "Yes, rarely; any depth.", "Q2 uses a recursive query."),
        ("Who can be an owner?", "People, families, dealers, states, museums.", "PARTY with PERSON / INSTITUTION + FAMILY."),
        ("How do curators express confidence?", "Fixed scale plus original wording.", "CLAIM.confidence + CLAIM.wording."),
        ("When sources disagree, is there one version?", "A best reconstruction; every claim stays.", "CLAIM ≠ OWNERSHIP_PERIOD, PERIOD_EVIDENCE."),
        ("Does a loan change ownership?", "No.", "A LOAN never starts or ends a period."),
        ("Can one loan cover several exhibitions?", "Yes — touring shows.", "LOAN — EXHIBITION is M:N."),
        ("Several conservators? A studio as conservator?", "Yes to both.", "RESTORATION — CONSERVATOR M:N; CONSERVATOR is a PARTY."),
        ("Where was an object kept?", "Current place and each event’s place.", "LOCATION hierarchy."),
        ("Are prices and insurance values recorded?", "Optional, often unknown.", "Nullable price and insurance columns."),
        ("History of each fragment’s holder?", "Only the current holder.", "One holder per OBJECT (known limit)."),
        ("Reliability of the source or the statement?", "Both.", "SOURCE.reliability + CLAIM.confidence."),
        ("End known but not the start?", "Normal; unknowns stay empty.", "Nullable years — never guessed."),
        ("Record which curator entered a claim?", "Not now.", "Not modelled; a ready change drill."),
    ]
    for part, (a, b) in enumerate(((0, 8), (8, 16))):
        s = D.frame("Β", f"Sixteen questions we asked the client  ({a + 1}–{b})",
                    "Each question became an assumption and then a modelling decision, so every table and column "
                    "can be defended by pointing at a question.")
        table(s, X0, 1.65, CW, ["#", "Question for the client", "Our assumption", "Effect on the model"],
              [[i + 1, *qs[i]] for i in range(a, b)], [0.45, 3.8, 2.95, 3.0], size=12.5, row_h=0.6)

    s = D.frame("Β", "Difficult cases hidden in the story",
                "Eighteen difficult cases came out of the interview; these seven are the ones the queries prove.")
    table(s, X0, 1.65, CW, ["In the story", "Hidden problem", "How the model handles it", "Proved by"], [
        ["“until about 1920”", "The end date is not exact.", "End stored as a range 1915–1925.", "Q1, Q4"],
        ["“sold in 1935 or 1937”", "Two sources, two dates for one sale.", "Each source makes its own CLAIM; both stay.", "Q10, Q3"],
        ["“confiscated”", "Ownership changed without a sale.", "ACQUISITION.method = CONFISCATION.", "Q6"],
        ["a fragment of a fragment", "Parts split again.", "Recursion at any depth (the rim chip).", "Q2"],
        ["two periods overlap", "An overlap must not look like a gap.", "Q1 keeps a running maximum of end years.", "Q1"],
        ["A until 1936, B from 1936", "A same-year handover is no contradiction.", "Q3 compares cores with a strict <.", "Q3"],
        ["an object with no history", "Zero periods is itself a gap.", "Q1 reports it as a 12-year gap (the helmet).", "Q1"]],
        [2.6, 2.9, 3.6, 1.1], size=12.5, row_h=0.62)

    # ---------------------------------------------------------------- Γ diagrams
    er = ROOT / "02-database-design"
    for fname, title, notes, how in [
        ("er_diagram_crowsfoot.png", "The E-R diagram — Crow’s Foot notation",
         "Crow's Foot maps straight onto foreign keys. Point at CLAIM, OWNERSHIP_PERIOD and the PERIOD_EVIDENCE link.",
         ["**|** exactly one, **o** zero, **<** many — read each end from the entity at the other side.",
          "**d** = disjoint EVENT subtypes; **o** = overlapping PARTY subtypes.",
          "Two recursive relationships: OBJECT part of OBJECT, LOCATION within LOCATION."]),
        ("er_diagram_chen.png", "The same model — Chen notation",
         "Chen shows every relationship as a diamond with its cardinality, which makes the M:N links obvious.",
         ["Rectangles = entities, diamonds = relationships, ovals = relationship attributes (stance, role).",
          "**1 / N / M** = cardinality; a double line = total participation.",
          "Editable source: `er_diagram.drawio` — open it at app.diagrams.net."])]:
        s = D.frame("Γ", title, notes)
        picture_fit(s, er / fname, X0, 1.55, 7.75, 5.35)
        card(s, 10.65, 1.6, XR - 10.65, 5.2, "How to read it", how, size=11.5, bullet=True)

    s = D.frame("Γ", "Design decisions we can defend",
                "Each row: the decision, the obvious alternative we rejected, and why. Finish with the logical model.")
    table(s, X0, 1.65, CW, ["Decision", "Rejected alternative", "Why"], [
        ["CLAIM separate from OWNERSHIP_PERIOD, linked by PERIOD_EVIDENCE", "One owner column per period",
         "Forces one version and deletes the rest; contradictions could not be queried."],
        ["Every start and end is a range of years", "One exact DATE", "“About 1920” cannot be one date without inventing precision."],
        ["PARTY supertype with subtypes", "Separate OWNER, LENDER, BORROWER tables", "The same museum plays every role; “owner” is a role."],
        ["Fragments are OBJECT rows with a recursive part-of", "A FRAGMENT table", "Fragments have the same attributes and can be split again."],
        ["Confidence: 4-level scale + original wording", "Free text, or a percentage", "Free text cannot be filtered; a percentage fakes precision."],
        ["The gap is calculated (Q1)", "A stored gap column", "Derived data goes wrong when a period is corrected."]],
        [3.9, 2.6, 3.7], size=12, row_h=0.55)
    textbox(s, X0, 6.15, CW, 0.8, "**Logical model (Member 5):** 17 relations in 3NF; composite foreign keys "
            "(event_id, event_type) make a subtype row match its parent’s type; two raw forms normalized from UNF to 3NF.",
            12.5, GREY)

    # ---------------------------------------------------------------- Δ workflow
    s = D.frame("Δ", "Six people, one story, one model",
                "Member 1 fixed the story and the E-R model, Member 5 the schema; Members 2-4 worked in parallel "
                "with their own fixtures; Member 6 merged everything; the final step moved all of it to SQL Server.")
    picture_fit(s, GEN / "workflow.png", X0, 1.6, CW, 5.0)
    textbox(s, X0, 6.62, CW, 0.35, "The project workflow, from the story to the final submission.", 11, GREY,
            italic=True, align=PP_ALIGN.CENTER)

    # ---------------------------------------------------------------- Ε members
    members = [
        ("Member 1", "Anthony Hany Hamdy", "Team lead · story · E-R diagram", [
            "Problem in our own words and the claims-vs-conclusions idea.",
            "Client interview: 16 questions → assumptions → decisions.",
            "E-R diagram in Crow’s Foot and Chen; solution document.",
            "Final integration on one database and this report."], "Diagrams, guide, integration"),
        ("Member 2", "Doha Mostafa", "Objects · fragments · loans · exhibitions", [
            "OBJECT with recursive part-of, LOCATION hierarchy.",
            "LOAN and EXHIBITION with the touring-loan M:N link.",
            "Q2 + Q2b (recursive CTE) and Q7.",
            "Fixed the Crow’s Foot notation problem."], "Same rows as on SQLite"),
        ("Member 3", "Sondos Ahmed", "Owners · ownership periods · events", [
            "PARTY with PERSON, INSTITUTION, FAMILY; CONSERVATOR.",
            "OWNERSHIP_PERIOD and the EVENT subtypes.",
            "Q1 gaps 1933–1945, Q4 provenance, Q6, Q8.",
            "Event totality enforced with triggers."], "42 / 42 tests passed"),
        ("Member 4", "Mohamed Khaled Eissa", "Sources · claims · uncertainty", [
            "SOURCE, CLAIM, confidence scale, PERIOD_EVIDENCE.",
            "Rules for uncertain dates (the definite core).",
            "Q3, Q5, Q9 and Q10.",
            "Found a real bug: unknown starts dropped by Q3."], "21 / 21 tests passed"),
        ("Member 5", "Youstina Emad", "Database designer", [
            "17 relations in 3NF; two forms normalized UNF → 3NF.",
            "Complete T-SQL schema with composite FKs.",
            "Filtered unique indexes for nullable columns.",
            "8 statements that must fail — each rejected."], "8 / 8 constraint tests"),
        ("Member 6", "Sarah Sayed", "Data · demo · bonus", [
            "One integrated dataset: 33 objects, 38 claims.",
            "Every query documented with its result.",
            "Problems log, final package, unified slides.",
            "The bonus system design."], "30 / 30 checks passed"),
    ]
    for part in (0, 3):
        s = D.frame("Ε", "The six members and their work" + ("  (1–3)" if part == 0 else "  (4–6)"),
                    "One card per member: what they owned and the result of their tests on SQL Server 2022.")
        w, g = (CW - 0.4) / 3, 0.2
        for i, (m, name, role, items, result) in enumerate(members[part:part + 3]):
            x = X0 + i * (w + g)
            rect(s, x, 1.65, w, 5.2, WHITE, GOLD, MSO_SHAPE.ROUNDED_RECTANGLE)
            rect(s, x, 1.65, w, 1.05, NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            textbox(s, x + 0.2, 1.73, w - 0.4, 0.3, m.upper(), 10.5, GOLD, BODY, True, after=0)
            textbox(s, x + 0.2, 2.02, w - 0.4, 0.5, name, 17, WHITE, HEAD, True, after=0)
            textbox(s, x + 0.2, 2.85, w - 0.4, 0.4, role, 12, TERRA, BODY, True, italic=True)
            textbox(s, x + 0.2, 3.3, w - 0.4, 2.6, items, 12.5, after=7, bullet=True)
            rect(s, x + 0.15, 6.05, w - 0.3, 0.6, PALE_TEAL, TEAL, MSO_SHAPE.ROUNDED_RECTANGLE)
            textbox(s, x + 0.2, 6.1, w - 0.4, 0.5, result, 13, TEAL, BODY, True, align=PP_ALIGN.CENTER,
                    anchor=MSO_ANCHOR.MIDDLE, after=0)

    # ---------------------------------------------------------------- Ζ database
    s = D.frame("Ζ", "Four SQL dialects became one: SQL Server",
                "Member 5's schema was already T-SQL and the lab machines run SSMS, so SQL Server was the common "
                "choice. Each rule below kept the meaning of the original code.")
    textbox(s, X0, 1.6, CW, 0.5, "Members had tested in SQL Server, PostgreSQL, MariaDB and SQLite. Every script was "
            "converted to T-SQL and re-run — every part gives the same results as before.", 13.5, GREY)
    table(s, X0, 2.25, CW, ["From (PostgreSQL / MariaDB / SQLite)", "To (SQL Server T-SQL)", "Why"], [
        ["`BOOLEAN`, `TRUE` / `FALSE`", "`BIT`, `1` / `0`", "SQL Server has no BOOLEAN type."],
        ["`event`, `source` as names", "`[event]`, `[source]`", "Reserved words are bracketed."],
        ["`GREATEST` / `LEAST`", "`CASE WHEN … END`", "Works on every SQL Server version."],
        ["`WITH RECURSIVE`", "`WITH`", "T-SQL recursive CTEs have no RECURSIVE keyword."],
        ["`STRING_AGG(x, ', ' ORDER BY k)`", "`… WITHIN GROUP (ORDER BY k)`", "T-SQL syntax."],
        ["`UNIQUE` on a nullable column", "filtered unique index", "SQL Server allows only one NULL in a UNIQUE column."],
        ["deferred constraint trigger", "`AFTER UPDATE, DELETE` trigger", "T-SQL has no deferred triggers."],
        ["(missing)", "`SET QUOTED_IDENTIFIER ON`", "Filtered indexes need it; sqlcmd has it off."]],
        [3.6, 3.3, 3.3], size=12, row_h=0.5)

    s = D.frame("Ζ", "Nothing lost: every part re-verified",
                "Quote only these numbers: they come from the saved runs. Then the two bugs the first real run found.")
    table(s, X0, 1.65, CW, ["Part", "What was checked", "Result on SQL Server 2022"], [
        ["Integrated database", "Row counts, Q1–Q10 + Q2b, near-misses, integrity, constraint tests", "**30 / 30 checks passed**"],
        ["Member 2 tests", "Q2, Q2b, Q7, checks, one constraint test", "Same rows as on SQLite"],
        ["Member 3 tests", "7 query checks, 24 gap-logic tests, 11 must-fail cases", "**42 / 42 passed**"],
        ["Member 4 tests", "Q3, Q5, Q9, Q10, integrity, 12 must-reject inserts", "**21 / 21 passed**"],
        ["Member 5 / 6 schema", "8 statements that must fail", "**8 / 8 PASS**"]],
        [2.6, 4.9, 2.7], size=12.5, bold_first=True, row_h=0.5)
    w = (CW - 0.3) / 2
    card(s, X0, 4.95, w, 1.9, "Bug 1 · QUOTED_IDENTIFIER",
         ["Under `sqlcmd` the filtered index failed (error 1934), so later tables were missing. "
          "Fix: a SET header in every file and `sqlcmd -I`."], size=12)
    card(s, X0 + w + 0.3, 4.95, w, 1.9, "Bug 2 · NULLs in UNIQUE columns",
         ["SQL Server allows one NULL in a UNIQUE column; two fragments without an accession number broke the "
          "test schemas. Fix: filtered unique indexes."], size=12)

    # ---------------------------------------------------------------- Η queries
    s = D.frame("Η", "Eleven queries — and what they prove",
                "Stress the near-misses: every query has a row in the data that must stay out, and the checker "
                "verifies it.")
    table(s, X0, 1.6, CW, ["Query (★ = required)", "Question", "Rows", "What the result shows"], [
        ["Q1 ★", "Ownership gaps > 5 years, 1933–1945", "4", "drawing 12 y, helmet 12 y, panel 7 y, vase 6 y; pendant absent"],
        ["Q2 ★", "Parts held by different institutions", "3", "vase 5 parts / 3 institutions, chest 2/2, statue 4/3"],
        ["Q2b", "Every part of each Q2 object", "11", "includes two parts whose holder is unknown (NULL)"],
        ["Q3 ★", "Claims that contradict each other", "6", "claim 12 vs claim 5; the same-year handover is absent"],
        ["Q4", "Full provenance of the Bronze vase", "6", "Weber family → City Museum, with supporting / contradicting claims"],
        ["Q5", "Weakly documented periods", "3", "periods 3 (Becker), 5 (Hartmann), 17 (Anna Weber)"],
        ["Q6", "Confiscated objects", "2", "vase from Becker, pendant from Kaufmann"],
        ["Q7", "Loans and exhibitions per object", "33", "vase 4 loans / 6 exhibitions; tablet 0 / 0"],
        ["Q8", "Restored more than once", "1", "vase: 3 restorations, 2 conservators"],
        ["Q9", "Claims against accepted periods", "2", "claim 2 (MEDIUM) before claim 12 (LOW)"],
        ["Q10", "Two dates for one event", "1", "vase sale 1935 vs 1937; overlapping claim 16 absent"]],
        [1.25, 3.2, 0.6, 5.15], size=11.5, bold_first=True, row_h=0.43)

    s = D.frame("Η", "Q4: the history of the Bronze vase",
                "Period 2 is both supported and contradicted. That is the model doing its job: the uncertainty "
                "stays visible.")
    table(s, X0, 1.65, CW, ["Period", "Owner", "Start", "End", "Ongoing", "Certainty", "Supported by", "Contradicted by"], [
        ["1", "Weber family", "?", "1915–1925", "0", "PROBABLE", "#11 Weber inventory", "—"],
        ["2", "Ludwig Kaufmann", "1935–1937", "1937", "0", "POSSIBLE", "#1 Lepke sale catalogue", "#2 Kaufmann letter"],
        ["3", "Hans Becker", "1937", "1938", "0", "PROBABLE", "#2 Kaufmann letter", "—"],
        ["4", "German Reich", "1938", "1939", "0", "CERTAIN", "#3 State inventory", "—"],
        ["5", "Galerie Hartmann", "1952", "1960", "0", "DOUBTFUL", "#13 interview; #35 invoice", "—"],
        ["6", "City Museum", "1960", "—", "1", "CERTAIN", "#18 accession register", "—"]],
        [0.75, 1.75, 1.05, 1.05, 0.85, 1.1, 2.0, 1.65], size=12, row_h=0.52)
    card(s, X0, 5.6, CW, 1.25, "Read it like a curator",
         ["**Period 2** is both supported (Lepke catalogue, 1935) and contradicted (Kaufmann’s letter, 1937). The gap "
          "1939–1952 is why the vase appears in Q1."], size=13)

    # ---------------------------------------------------------------- Θ bonus
    s = D.frame("Θ", "What the bonus asks for — 5 extra marks",
                "The bonus is optional, worth 5 marks on top of 15, in at most 8 pages. Three rules: core first, no "
                "generic design, everything explained.")
    table(s, X0, 1.6, CW, ["Requirement", "What it means", "Marks"], [
        ["1. Services", "4–7 services by business area; each table owned by exactly one service", "1.5"],
        ["2. Architecture", "Clients, gateway, services + datastores, broker, caches, external systems; sync vs async", "1"],
        ["3. Communication", "One query that needs two services — how it is answered", "(with 2)"],
        ["4. Design patterns", "≥ 4: ≥ 1 architectural, ≥ 2 object-oriented, each with a class diagram", "1.5"],
        ["5. Critical flow", "Idea 4: add a new ownership claim — including when a service is down", "0.5"],
        ["6. Security", "User roles, what each can see or do, where it is checked", "—"],
        ["Defence", "Any member can explain any service or pattern", "0.5"]],
        [2.3, 6.9, 1.0], size=12.5, bold_first=True, row_h=0.5)
    w = (CW - 0.4) / 3
    for i, (t, b) in enumerate([("Core first", "The bonus counts only if the core design is complete."),
                                ("No generic design", "Services and patterns must name our idea and our tables."),
                                ("Explain everything", "Any member may be asked about any part.")]):
        card(s, X0 + i * (w + 0.2), 5.65, w, 1.2, t, [b], size=12)

    s = D.frame("Θ", "How we answered each requirement",
                "Five services, each owning whole tables; six patterns, each tied to a problem in our story; the "
                "document is 6 pages.")
    table(s, X0, 1.6, CW, ["Requirement", "Our answer"], [
        ["Services", "Catalog · Parties & Ownership · Events & Conservation · Exhibitions & Loans · Provenance Evidence "
                     "— all 17 tables owned once"],
        ["Architecture", "4 clients → API gateway (OIDC, rate limit, Redis cache) → 5 services, each with its own SQL Server "
                         "database; broker for 6 domain events; object storage, e-mail, maps, audit log"],
        ["Communication", "Q2: Catalog runs the recursive fragment query, the gateway resolves institution names in one "
                          "batch call; a read model is refreshed by InstitutionRenamed events"],
        ["Patterns", "API Gateway, Database per Service, Publish–Subscribe; Composite (fragments), Strategy (gap "
                     "meanings), State (claim review that never deletes)"],
        ["Critical flow", "17 steps; claim + evidence + outbox row in one transaction; failures A/B/C: fail closed, "
                          "clean 503, or outbox retry with idempotency"],
        ["Security", "8 roles from public visitor to auditor; checked at the gateway and again in each service"]],
        [2.0, 8.2], size=12.5, bold_first=True, row_h=0.72)

    bonus = ROOT / "05-bonus-system-design" / "diagrams"
    for fname, title, notes, side_t, side in [
        ("architecture.png", "Architecture: five services, five databases",
         "Solid arrows wait for an answer (synchronous); dashed arrows are events through the broker (asynchronous).",
         "Reading the figure", ["**Solid** = synchronous call, **dashed** = asynchronous event.",
                                "Each service owns its own SQL Server database — no shared tables.",
                                "No payment system: nothing is sold in this story."]),
        ("patterns.png", "Six design patterns from our story",
         "Three architectural, three object-oriented with UML class diagrams. Each one solves a problem in our story.",
         "Why each pattern", ["**Composite** — fragments of fragments.",
                              "**Strategy** — definite vs possible gaps.",
                              "**State** — a claim is reviewed, never deleted.",
                              "**Pub–Sub** — many parts react to a new claim."]),
        ("sequence.png", "Critical flow: adding a new ownership claim",
         "Walk the 17 steps, then the three failure cases: A fail closed, B clean 503, C outbox retry.",
         "If a service fails", ["**A** Catalog down → fail closed, nothing saved.",
                                  "**B** Ownership down → clean 503, curator retries.",
                                  "**C** Broker down → the outbox row is retried; idempotent consumers."])]:
        s = D.frame("Θ", title, notes)
        picture_fit(s, bonus / fname, X0, 1.55, 7.75, 5.35)
        card(s, 10.65, 1.6, XR - 10.65, 5.2, side_t, side, size=11.5, bullet=True)

    # ---------------------------------------------------------------- Ι problems
    s = D.frame("Ι", "Seven real problems — and what we learned",
                "Each row is a real problem from the log: what went wrong, why, the fix and the lesson.")
    table(s, X0, 1.6, CW, ["#", "Problem", "Why", "Fix", "Lesson"], [
        ["1", "Crow’s Foot drawn without the notation", "AI figure; text checked more than drawing",
         "Redrawn with real symbols and a legend", "Read a diagram end by end"],
        ["2", "Each member on a different dialect", "No early DBMS decision", "One dataset, then one DBMS",
         "Decide the DBMS in week 1"],
        ["3", "Plan numbers ≠ executed results", "Plan written on older data", "Only saved output is quoted",
         "No saved file → it is a guess"],
        ["4", "Two “vases” with opposite test roles", "Fixtures reused natural names", "Renumbered and renamed",
         "Identity is part of the test"],
        ["5", "No SQL Server to verify T-SQL (closed)", "Integration machine had none", "Full run: 30 / 30",
         "Run the version you will demo"],
        ["6", "Schema failed under sqlcmd", "QUOTED_IDENTIFIER off in sqlcmd", "SET header + `sqlcmd -I`",
         "Test with the exact tool"],
        ["7", "UNIQUE on a nullable column", "SQL Server allows one NULL", "Filtered unique indexes",
         "Constraints differ between DBMSs"]],
        [0.4, 2.75, 2.45, 2.35, 2.25], size=11.5, row_h=0.62)

    # ---------------------------------------------------------------- Κ finish
    s = D.frame("Κ", "Run it and check it — one command",
                "Show run_sqlserver.py ending with ALL 30 CHECKS PASSED. The folder map is the submission.")
    table(s, X0, 1.6, CW, ["Command (in final-submission)", "What it does"], [
        ["`.\\run_demo.ps1`", "Creates MuseumProvenanceDB and runs the four SQL files with sqlcmd"],
        ["`python verification\\run_sqlserver.py`", "Runs everything and checks 30 items → ALL 30 CHECKS PASSED"],
        ["`python tools/run_tests.py`", "In each member folder: re-runs that member’s own tests on SQL Server"]],
        [4.0, 6.2], size=12.5, row_h=0.5)
    table(s, X0, 3.85, CW, ["Folder", "Deliverable"], [
        ["`01-solution-document/`", "Solution document (DOCX + PDF)"],
        ["`02-database-design/`", "E-R diagrams, logical model, normalization, schema, constraint tests"],
        ["`03-problems-log/` · `04-data-and-queries/`", "Seven problems; sample data, Q1–Q10 + Q2b, outputs, documentation"],
        ["`05-bonus-system-design/`", "Bonus system design (DOCX + PDF) and its three diagrams"],
        ["`06-project-report/` · `presentation/`", "This report (DOCX, PDF, PPTX) and the 8-slide talk"]],
        [4.0, 6.2], size=12, row_h=0.46)

    s = D.frame("Κ", "Known limits and what we learned",
                "End honestly: say the limits before you are asked, then the three lessons.")
    w = (CW - 0.3) / 2
    card(s, X0, 1.65, w, 5.15, "Known limits", [
        "Only the current holder and location are stored — no custody history.",
        "Two ownership periods may overlap on purpose; Q1 copes instead of forbidding it.",
        "Q3 reports definite contradictions only; two open-ended owners are not compared.",
        "SQL stops an object being its own part, but not a longer cycle."], size=16, bullet=True)
    card(s, X0 + w + 0.3, 1.65, w, 5.15, "What we learned", [
        "Keep evidence and conclusions apart, and uncertainty becomes something you can query.",
        "A part that passes its own tests is not the project working: integration needs an owner and one database.",
        "Quote only numbers from a saved run — and run the exact version and tool you will demo."],
        fill=PALE_TEAL, edge=TEAL, title_color=TEAL, size=16, bullet=True)

    # ---------------------------------------------------------------- thank you
    s = D.new("Thank the audience and invite questions; any member can answer any part.")
    bg = crop_to(IMG / "idea.jpg", STRIPS / "thanks_bg.jpg", SW / SH, 0.5, 0.35, 1600)
    s.shapes.add_picture(str(bg), 0, 0, Inches(SW), Inches(SH))
    rect(s, 0, 0, 6.6, SH, NAVY, alpha=0.9)
    rect(s, 6.6, 0, 0.06, SH, GOLD)
    rect(s, 0.6, 0.8, 5.4, 0.04, GOLD)
    textbox(s, 0.6, 2.0, 5.6, 0.9, "Ευχαριστούμε", 44, "E3C887", HEAD, True, after=0)
    textbox(s, 0.6, 2.9, 5.6, 0.6, "Thank you", 28, WHITE, HEAD, italic=True, after=0)
    textbox(s, 0.6, 3.9, 5.6, 1.4, ["Questions are welcome — any member can explain any part of the model, "
                                    "the queries or the bonus design."], 15, "C9CED6")
    textbox(s, 0.6, 5.6, 5.6, 0.4, "Museum Provenance · Idea 4 · SQL Server 2022", 12, GOLD, BODY, True)
    rect(s, 0.6, 6.7, 5.4, 0.04, GOLD)
    cr = CREDITS["idea"]
    textbox(s, 6.9, 7.12, SW - 7.1, 0.3, f"Zeus of Otricoli, Vatican Museums · {cr['license']}", 8, "F2EDE3",
            align=PP_ALIGN.RIGHT, after=0)

    # ---------------------------------------------------------------- credits
    s = D.new()
    D.strip(s, "closing", 0.5, "Ω", "IMAGE CREDITS")
    textbox(s, X0, 0.34, CW, 0.3, "CREDITS", 11, GOLD, BODY, True, after=0)
    textbox(s, X0, 0.6, CW, 0.7, "Image credits", 28, NAVY, HEAD, True, after=0)
    rect(s, X0, 1.32, 1.4, 0.05, GOLD)
    D.footer(s)
    table(s, X0, 1.6, CW, ["Used for", "Image (Wikimedia Commons)", "Author", "Licence"],
          [[k, c["title"].rsplit(".", 1)[0][:70], c["artist"][:34], c["license"]] for k, c in CREDITS.items()],
          [1.3, 5.4, 2.3, 1.2], size=9.5, row_h=0.36)
    textbox(s, X0, 6.4, CW, 0.5, "Photos are unchanged apart from cropping and resizing. Diagrams were drawn by the "
            "team. AI tools were used as drafting and review aids; every number was checked against the saved outputs.",
            10, GREY, italic=True)

    D.number_pages()
    D.prs.save(OUT)

    # diagrams in vector form (SVG next to each PNG)
    sys.path.insert(0, str(ROOT / "tools"))
    from sharpen_docx import sharpen_pptx
    pairs = [(GEN / "workflow.png", GEN / "workflow.svg")]
    pairs += [(er / f"{n}.png", er / f"{n}.svg") for n in ("er_diagram_crowsfoot", "er_diagram_chen")]
    pairs += [(bonus / f"{n}.png", bonus / f"{n}.svg") for n in ("architecture", "patterns", "sequence")]
    n = sharpen_pptx(OUT, [(None, p, v) for p, v in pairs])
    print("wrote", OUT, "-", len(D.slides), "slides,", n, "diagrams in vector form")


if __name__ == "__main__":
    build()
