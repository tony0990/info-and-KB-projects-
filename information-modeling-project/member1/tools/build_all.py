"""Rebuild every Member 1 output in order: diagrams -> PNGs -> slides + guide PDFs -> Word file.

Run from anywhere: python tools/build_all.py
Needs Python 3 with PyMuPDF, Pillow and python-docx, plus Google Chrome (or Edge).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ["build_diagrams.py", "render_png.py", "build_pdfs.py", "build_docx.py"]

for step in STEPS:
    print(f"== {step}")
    subprocess.run([sys.executable, os.path.join(HERE, step)], cwd=HERE, check=True)
print("done")
