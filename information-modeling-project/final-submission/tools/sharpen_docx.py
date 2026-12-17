#!/usr/bin/env python3
"""Make the diagrams in a Word file print sharp.

For each picture whose PNG matches one of the given files, this:
  * optionally swaps in a new high-resolution PNG (and keeps the width, fixing the height),
  * attaches the vector SVG version (Word 2016+ draws the SVG and exports it to PDF as vectors;
    older readers fall back to the PNG),
and it turns on "Do not compress images in file", so Word stops shrinking photos to 200 ppi.

Usage from Python:
    from sharpen_docx import sharpen
    sharpen("doc.docx", [(old_png_bytes_or_None, "new.png", "new.svg"), ...])
"""
import hashlib
from pathlib import Path

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from PIL import Image

SVG_EXT_URI = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"
ASVG = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def _md5(b):
    return hashlib.md5(b).hexdigest()


def no_compress(doc):
    settings = doc.settings.element
    if settings.find(qn("w:doNotAutoCompressPictures")) is None:
        settings.append(OxmlElement("w:doNotAutoCompressPictures"))


def sharpen(docx_path, items):
    """items: list of (match, new_png, svg). match = bytes of the PNG currently in the file
    (or None to match new_png itself)."""
    doc = Document(docx_path)
    no_compress(doc)
    wanted = {}
    for match, new_png, svg in items:
        new_bytes = Path(new_png).read_bytes()
        key = _md5(match if match is not None else new_bytes)
        wanted[key] = (new_bytes, Path(new_png), Path(svg).read_bytes())
    done = 0
    svg_no = sum(1 for p in doc.part.package.iter_parts() if str(p.partname).endswith(".svg"))
    for shape in doc.inline_shapes:
        blip = shape._inline.graphic.graphicData.pic.blipFill.blip
        part = doc.part.related_parts[blip.embed]
        hit = wanted.get(_md5(part.blob))
        if not hit:
            continue
        new_bytes, new_png, svg_bytes = hit
        if part.blob != new_bytes:
            part._blob = new_bytes
            w, h = Image.open(new_png).size
            shape.height = int(shape.width * h / w)
        # drop an older SVG extension, then attach the vector version
        for ext_lst in blip.findall(qn("a:extLst")):
            blip.remove(ext_lst)
        svg_no += 1
        svg_part = Part(PackURI(f"/word/media/diagram_vector{svg_no}.svg"), "image/svg+xml", svg_bytes,
                        doc.part.package)
        rid = doc.part.relate_to(svg_part, RT.IMAGE)
        ext_lst = parse_xml(
            f'<a:extLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            f'<a:ext uri="{SVG_EXT_URI}"><asvg:svgBlip xmlns:asvg="{ASVG}" xmlns:r="{R_NS}" r:embed="{rid}"/>'
            f'</a:ext></a:extLst>')
        blip.append(ext_lst)
        done += 1
    doc.save(docx_path)
    return done


def sharpen_pptx(pptx_path, items):
    """Same idea for PowerPoint: items = list of (match_bytes_or_None, new_png, svg).
    When the PNG is swapped, the picture keeps its width and centre, and the height follows the new image."""
    from pptx import Presentation
    from pptx.opc.package import Part as PPart
    from pptx.opc.packuri import PackURI as PURI

    prs = Presentation(pptx_path)
    wanted = {}
    for match, new_png, svg in items:
        new_bytes = Path(new_png).read_bytes()
        wanted[_md5(match if match is not None else new_bytes)] = (new_bytes, Path(new_png), Path(svg).read_bytes())
    done, svg_no = 0, 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.shape_type != 13:
                continue
            hit = wanted.get(_md5(shape.image.blob))
            if not hit:
                continue
            new_bytes, new_png, svg_bytes = hit
            blip = shape._element.blipFill.find(qn("a:blip"))
            if shape.image.blob != new_bytes:
                part = slide.part.related_part(blip.get(qn("r:embed")))
                part._blob = new_bytes
                w, h = Image.open(new_png).size
                centre = shape.top + shape.height // 2
                shape.height = int(shape.width * h / w)
                shape.top = centre - shape.height // 2
            for ext_lst in blip.findall(qn("a:extLst")):
                blip.remove(ext_lst)
            svg_no += 1
            svg_part = PPart(PURI(f"/ppt/media/diagram_vector{svg_no}.svg"), "image/svg+xml", prs.part.package, svg_bytes)
            rid = slide.part.relate_to(svg_part, RT.IMAGE)
            blip.append(parse_xml(
                f'<a:extLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                f'<a:ext uri="{SVG_EXT_URI}"><asvg:svgBlip xmlns:asvg="{ASVG}" xmlns:r="{R_NS}" r:embed="{rid}"/>'
                f'</a:ext></a:extLst>'))
            done += 1
    prs.save(pptx_path)
    return done
