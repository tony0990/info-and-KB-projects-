#!/usr/bin/env python3
"""Build slides/Member6_Slides.pptx (2 slides + 1 backup) with speaker notes.
Needs python-pptx: verification/.venv/bin/pip install python-pptx
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
NAVY = RGBColor(0x1B, 0x2A, 0x4A)
GOLD = RGBColor(0xC5, 0x9A, 0x3A)
GREY = RGBColor(0x44, 0x44, 0x44)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def slide(title, bullets, notes, footer):
    s = prs.slides.add_slide(blank)
    bar = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(1.15))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    tx = s.shapes.add_textbox(Inches(0.6), Inches(0.22), Inches(12), Inches(0.8))
    p = tx.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(34); p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    body = s.shapes.add_textbox(Inches(0.7), Inches(1.7), Inches(12), Inches(5))
    tf = body.text_frame; tf.word_wrap = True
    for i, (text, size, bold) in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = text
        p.font.size = Pt(size); p.font.bold = bold
        p.font.color.rgb = GOLD if bold else GREY
        p.space_after = Pt(16)
    foot = s.shapes.add_textbox(Inches(0.6), Inches(6.95), Inches(12), Inches(0.4))
    p = foot.text_frame.paragraphs[0]
    p.text = footer
    p.font.size = Pt(14); p.font.color.rgb = GREY
    s.notes_slide.notes_text_frame.text = notes
    return s


slide(
    "The database proves itself — live demo",
    [("17 tables  ·  33 objects  ·  38 claims  ·  26 ownership periods", 28, True),
     ("Q1  ownership gaps 1933–1945  →  4 objects", 26, False),
     ("Q2  parts at different institutions  →  vase, chest, statue", 26, False),
     ("Q3  contradicting claims  →  6 pairs", 26, False),
     ("Watch what does NOT appear.", 30, True)],
    "I am Member 6, data and demo. Everything you saw is one database: "
    "17 tables, and the sample data is one coherent story - the Bronze "
    "vase - plus the awkward cases each member designed. Q1: four "
    "objects, drawing and helmet 12 years, panel 7, vase 6; the gold "
    "pendant is absent because its periods overlap. Q2: vase 5 parts "
    "at 3 institutions, chest 2 at 2, statue 4 at 3; the silver bowl "
    "is absent, parts in one place. Q3: six pairs; the ceramic plate "
    "same-year handover 1936 is absent. Full saved output in "
    "outputs/query_results.txt, from a real run on SQL Server, our one "
    "common database.",
    "Member 6 · Data & demo · part 7")

slide(
    "Two problems we actually hit",
    [("Four dialects, no integration.", 30, True),
     ("Fixtures passed alone; nothing ran together. "
      "→ One dataset, one DBMS (SQL Server), single source.", 24, False),
     ("Plan numbers ≠ executed numbers.", 30, True),
     ("Q3 is 6 pairs, not 5 — a NULL-start bug hid a real contradiction. "
      "→ Only saved output is quoted.", 24, False)],
    "Two problems from our log. First, every member tested on a "
    "different database - SQL Server, PostgreSQL, MariaDB, SQLite - so "
    "each part passed alone and nothing ran together. We merged into "
    "one dataset from a single source and moved every script to SQL "
    "Server, our one common database. Second, "
    "the plan numbers were stale: Q3 returns six pairs, not five. Since "
    "then we only quote numbers from saved output. A part passing its "
    "own tests is not the project working.",
    "Member 6 · Data & demo · part 8 (with Member 1)")

slide(
    "Backup — expected results",
    [("Q1: 4 rows — pendant absent (overlap)", 24, False),
     ("Q2: 3 rows — silver bowl absent (one place)", 24, False),
     ("Q3: 6 pairs — plate handover absent (1936)", 24, False),
     ("Q7: vase 4 loans / 6 exhibitions · mask 2 / 3 · tablet 0 / 0", 24, False),
     ("Q10: 1 pair — overlapping range claim absent", 24, False)],
    "Backup only if asked. Full table in README.md and "
    "outputs/query_results.txt.",
    "Member 6 · backup")

out = ROOT / "slides" / "Member6_Slides.pptx"
prs.save(out)
print("wrote", out)
