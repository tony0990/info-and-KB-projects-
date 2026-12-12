"""Build Member 1's PDFs from the HTML sources in this folder.

  slides.html -> ../Member1_Slides.pdf   (16:9, parts 1, 2, 8 + one backup slide)
               -> slide_N.png             (thumbnails used inside the guide)
  guide.html + content.py -> ../Member1_Guide.pdf    (everything Member 1 must do, hand in, present and say)

Run: python tools/build_pdfs.py   (needs Google Chrome or Edge, and PyMuPDF: pip install pymupdf)
"""
import os
import subprocess
import sys
import tempfile

import fitz  # PyMuPDF
from html import escape

import content as C

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
PROFILE = os.path.join(tempfile.gettempdir(), "member1_pdf_profile")


def print_pdf(src, out):
    exe = next(b for b in BROWSERS if os.path.exists(b))
    url = "file:///" + os.path.join(HERE, src).replace("\\", "/")
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={PROFILE}",
                    "--no-pdf-header-footer", "--virtual-time-budget=20000", "--run-all-compositor-stages-before-draw",
                    f"--print-to-pdf={out}", url], check=True, capture_output=True, timeout=180)
    n = len(fitz.open(out))
    print(f"{os.path.basename(out)}: {n} pages")
    return out


def e(t):
    return escape(t, quote=False)


def table(head, rows, widths=None, pick=None):
    """head: column titles; rows: lists of HTML cell strings; pick(i) -> highlight row i."""
    w = widths or [None] * len(head)
    th = "".join(f'<th style="width:{x}">{h}</th>' if x else f"<th>{h}</th>" for h, x in zip(head, w))
    body = []
    for i, r in enumerate(rows):
        cls = ' class="pick"' if pick and pick(i) else ""
        body.append(f"<tr{cls}>" + "".join(r) + "</tr>")
    return f"<table><thead><tr>{th}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def fill_guide():
    q = table(["#", "Question for the client", "Our assumption", "Effect on the model"],
              [[f'<td class="n">{i}</td>', f"<td><b>{e(a)}</b></td>", f"<td>{e(b)}</td>", f"<td>{e(c)}</td>"]
               for i, (a, b, c, _) in enumerate(C.QUESTIONS, 1)],
              ["4%", "31%", "33%", None], pick=lambda i: C.QUESTIONS[i][3])
    cases = table(["#", "In the story", "Hidden problem", "How the model handles it", "Proved by"],
                  [[f'<td class="n">{i}</td>', f"<td><b>{e(a)}</b></td>", f"<td>{e(b)}</td>", f"<td>{e(c)}</td>",
                    f'<td class="q">{e(d)}</td>'] for i, (a, b, c, d) in enumerate(C.CASES, 1)],
                  ["4%", "22%", "26%", None, "9%"])
    ents = table(["Entity class", "What makes something an instance", "What makes each one different", "Main attributes"],
                 [[f'<td class="ent">{e(a)}</td>', f"<td>{e(b)}</td>", f"<td>{e(c)}</td>", f"<td>{e(d)}</td>"]
                  for a, b, c, d in C.ENTITIES], ["19%", "36%", "24%", None])
    assoc = table(["Associative entity", "Meaning", "Identifier", "Own attributes"],
                  [[f'<td class="ent">{e(a)}</td>', f"<td>{e(b)}</td>", f"<td><code>{e(c)}</code></td>", f"<td>{e(d)}</td>"]
                   for a, b, c, d in C.ASSOCIATIVE], ["25%", "37%", "22%", None])
    rels = table(["#", "Relationship", "Sentence 1", "Sentence 2", "Type", "By"],
                 [[f'<td class="n">{a}</td>', f"<td><b>{e(b)}</b></td>", f"<td>{e(c)}</td>", f"<td>{e(d)}</td>",
                   f"<td>{e(t)}</td>", f"<td>{e(o)}</td>"] for a, b, c, d, t, o in C.RELATIONSHIPS],
                 ["4%", "21%", "27%", "27%", "12%", None], pick=lambda i: C.RELATIONSHIPS[i][0] == "22")
    dec = table(["#", "Decision", "Rejected alternative", "Why"],
                [[f'<td class="n">{a}</td>', f"<td><b>{e(b)}</b></td>", f"<td>{e(c)}</td>", f"<td>{e(d)}</td>"]
                 for a, b, c, d in C.DECISIONS], ["4%", "32%", "22%", None],
                pick=lambda i: C.DECISIONS[i][0] in ("1", "2"))
    qr = table(["Query", "Question", "Expected result", "Must NOT appear", "OK"],
               [[f'<td class="q">{a}</td>', f"<td>{e(b)}</td>", f"<td>{e(c)}</td>", f"<td>{e(d)}</td>",
                 '<td><span class="box"></span></td>'] for a, b, c, d in C.QUERY_REVIEW],
               ["6%", "24%", "37%", "27%", None])
    ul = lambda xs: '<ul class="tight">' + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    parts = {
        "PROBLEM": "".join(f"<p>{e(x)}</p>" for x in C.PROBLEM),
        "KEY_IDEA": e(C.KEY_IDEA), "QUESTIONS": q, "CASES": cases, "ENTITIES": ents, "ASSOC": assoc,
        "RELS": rels, "DECISIONS": dec, "LIMITS": ul(C.LIMITS), "EXTRAS": ul(C.EXTRAS),
        "CITATION": "".join(f"<p>{e(x)}</p>" for x in C.CITATION), "QUERY_REVIEW": qr,
    }
    s = open(os.path.join(HERE, "guide.html"), encoding="utf-8").read()
    for k, v in parts.items():
        s = s.replace("{{" + k + "}}", v)
    assert "{{" not in s, "unfilled placeholder in guide.html"
    out = os.path.join(HERE, "_guide_built.html")
    open(out, "w", encoding="utf-8").write(s)
    return "_guide_built.html"


def main():
    slides = print_pdf("slides.html", os.path.join(ROOT, "Member1_Slides.pdf"))
    doc = fitz.open(slides)
    for i, page in enumerate(doc, 1):
        page.get_pixmap(dpi=110).save(os.path.join(HERE, f"slide_{i}.png"))
    doc.close()
    print_pdf(fill_guide(), os.path.join(ROOT, "Member1_Guide.pdf"))


if __name__ == "__main__":
    sys.exit(main())
