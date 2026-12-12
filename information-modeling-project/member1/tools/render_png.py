"""Render the .drawio pages to PNG with the official draw.io viewer in headless Edge/Chrome.

Run: python tools/render_png.py   (needs internet once to load viewer.diagrams.net)
"""
import html, json, os, subprocess, sys, tempfile, re

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.normpath(os.path.join(HERE, "..", "diagrams"))
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
PROFILE = os.path.join(tempfile.gettempdir(), "drawio_render_profile")


def render(drawio, png, width, height, scale=2):
    xml = open(os.path.join(DIAG, drawio), encoding="utf-8").read()
    cfg = {"highlight": "#0000ff", "nav": False, "resize": False, "toolbar": "", "lightbox": False,
           "border": 0, "xml": xml, "page": 0}
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;background:#fff;overflow:hidden}}</style></head><body>
<div class="mxgraph" style="width:{width}px" data-mxgraph="{html.escape(json.dumps(cfg))}"></div>
<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>"""
    tmp = os.path.join(tempfile.gettempdir(), f"render_{os.path.splitext(drawio)[0]}.html")
    open(tmp, "w", encoding="utf-8").write(page)
    exe = next(b for b in BROWSERS if os.path.exists(b))
    out = os.path.join(DIAG, png)
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={PROFILE}", "--hide-scrollbars", f"--force-device-scale-factor={scale}",
                    f"--window-size={width},{height}", "--virtual-time-budget=25000", f"--screenshot={out}",
                    "file:///" + tmp.replace("\\", "/")], check=True, capture_output=True, timeout=120)
    print("wrote", out)


if __name__ == "__main__":
    render("er_diagram_crowsfoot.drawio", "er_diagram_crowsfoot.png", 1980, 1490)
    render("er_diagram_chen.drawio", "er_diagram_chen.png", 2780, 2080, scale=1.5)


def slide_crop():
    """Tight crop of the Crow's Foot PNG without its title, for slides and the printed guide."""
    from PIL import Image, ImageChops
    im = Image.open(os.path.join(DIAG, "er_diagram_crowsfoot.png")).convert("RGB")
    body = im.crop((0, 215, im.width, im.height))
    bbox = ImageChops.difference(body, Image.new("RGB", body.size, (255, 255, 255))).getbbox()
    l, t, r, b = bbox
    body.crop((max(l - 20, 0), max(t - 20, 0), min(r + 20, body.width), min(b + 20, body.height))).save(
        os.path.join(DIAG, "er_diagram_crowsfoot_tight.png"))
    print("wrote er_diagram_crowsfoot_tight.png")


if __name__ == "__main__":
    slide_crop()
