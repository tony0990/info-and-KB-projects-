"""Render the .drawio pages to vector SVG (and a vector PDF) with the draw.io viewer in headless Chrome/Edge.

Chrome prints the viewer page to a one-page vector PDF; PyMuPDF turns that page into SVG (text as paths,
so it looks the same everywhere). Vector images stay sharp at any zoom in Word and in exported PDFs.
Run: python tools/render_svg.py   (needs internet once to load viewer.diagrams.net, and PyMuPDF)
"""
import html
import json
import os
import subprocess
import tempfile

import fitz

from render_png import BROWSERS, DIAG, PROFILE


def render(drawio, base, width, height):
    xml = open(os.path.join(DIAG, drawio), encoding="utf-8").read()
    cfg = {"highlight": "#0000ff", "nav": False, "resize": False, "toolbar": "", "lightbox": False,
           "border": 0, "xml": xml, "page": 0}
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: {width}px {height}px; margin: 0 }}
html,body{{margin:0;padding:0;background:#fff;overflow:hidden}}</style></head><body>
<div class="mxgraph" style="width:{width}px" data-mxgraph="{html.escape(json.dumps(cfg))}"></div>
<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>"""
    tmp = os.path.join(tempfile.gettempdir(), f"render_{os.path.splitext(drawio)[0]}_svg.html")
    open(tmp, "w", encoding="utf-8").write(page)
    exe = next(b for b in BROWSERS if os.path.exists(b))
    pdf = os.path.join(DIAG, base + ".pdf")
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={PROFILE}",
                    "--no-pdf-header-footer", "--virtual-time-budget=25000", f"--print-to-pdf={pdf}",
                    "file:///" + tmp.replace("\\", "/")], check=True, capture_output=True, timeout=120)
    doc = fitz.open(pdf)
    pg = doc[0]
    # crop the empty page margin around the drawing (12 pt border)
    box = fitz.Rect()
    for dr in pg.get_drawings():
        if dr["rect"].width < pg.rect.width * 0.95 or dr["rect"].height < pg.rect.height * 0.95:
            box |= dr["rect"]
    for blk in pg.get_text("blocks"):
        box |= fitz.Rect(blk[:4])
    pg.set_cropbox((box + (-12, -12, 12, 12)) & pg.rect)
    doc.save(pdf + ".tmp", garbage=3, deflate=True)
    doc.close()
    os.replace(pdf + ".tmp", pdf)
    doc = fitz.open(pdf)
    svg = doc[0].get_svg_image(text_as_path=True)
    open(os.path.join(DIAG, base + ".svg"), "w", encoding="utf-8").write(svg)
    print("wrote", base + ".pdf /", base + ".svg", "pages:", len(doc))


if __name__ == "__main__":
    render("er_diagram_crowsfoot.drawio", "er_diagram_crowsfoot", 1980, 1490)
    render("er_diagram_chen.drawio", "er_diagram_chen", 2780, 2080)
