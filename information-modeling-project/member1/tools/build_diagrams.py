"""Generate the Museum Provenance conceptual E-R diagram (Member 1, task M1-04).

One model definition -> three files that always agree:
  diagrams/er_diagram.drawio          two pages: Crow's Foot + Chen   (open in app.diagrams.net)
  diagrams/er_diagram_crowsfoot.drawio / er_diagram_chen.drawio  (single-page copies)
  diagrams/er_diagram.mmd             Mermaid version                 (open in mermaid.live)

Run:  python tools/build_diagrams.py      (from the member1 folder)
Conceptual model only: entities, identifiers, descriptive attributes, relationships,
subtypes. No foreign keys (those appear only in Member 5's logical model).
"""
from __future__ import annotations

import os
import re
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "diagrams"))

# ---------------------------------------------------------------- palette
NAVY, TEAL, SLATE, INK, LINE = "#1f3a5f", "#0f766e", "#64748b", "#1e293b", "#475569"
SUB_FILL, SUB_INK = "#e2e8f0", "#1f3a5f"

# ---------------------------------------------------------------- entities
# name: (x, y, width, attributes, kind)   first attribute = identifier (underlined)
# kind: "main" | "key" (the key idea, coloured) | "sub" (subtype)
ENT = {
    "SOURCE":           (60,   100, 220, ["source_id", "title", "source_type", "author", "pub_year", "reference", "reliability"], "main"),
    "CLAIM":            (440,  100, 220, ["claim_id", "claim_type (OWNERSHIP / EVENT)", "start_from – start_to", "end_from – end_to", "confidence", "wording", "page_ref"], "key"),
    "OWNERSHIP_PERIOD": (840,  100, 220, ["period_id", "start_from – start_to", "end_from – end_to", "is_ongoing", "certainty"], "main"),
    "LOCATION":         (60,   470, 220, ["location_id", "name", "location_type"], "main"),
    "OBJECT":           (440,  470, 220, ["object_id", "accession_no (optional, unique)", "title", "object_type"], "main"),
    "EVENT":            (840,  470, 220, ["event_id", "event_type", "year_from – year_to", "notes"], "main"),
    "RESTORATION":      (620,  790, 200, ["treatment", "condition_before", "condition_after"], "sub"),
    "LOAN":             (850,  790, 200, ["insurance_value"], "sub"),
    "ACQUISITION":      (1080, 790, 200, ["method", "price_amount", "currency"], "sub"),
    "PARTY":            (1430, 790, 250, ["party_id", "name", "party_type (PERSON/INSTITUTION/FAMILY)"], "main"),
    "INSTITUTION":      (1225, 1040, 190, ["institution_type"], "sub"),
    "PERSON":           (1460, 1040, 190, ["birth_year", "death_year"], "sub"),
    "CONSERVATOR":      (1695, 1040, 190, ["specialty"], "sub"),
    "EXHIBITION":       (850,  1040, 220, ["exhibition_id", "title", "start_date", "end_date"], "main"),
}
HEAD, ROW, PAD = 30, 20, 8


def box(name):
    x, y, w, attrs, _ = ENT[name]
    return x, y, w, HEAD + ROW * len(attrs) + PAD


# ---------------------------------------------------------------- relationships
# (num, source, target, verb, src_card, tgt_card, route points incl. both ends,
#  src_total, tgt_total, relationship attribute)   numbering = team doc #1-21 (+ #22 new)
# card: "1" exactly one | "01" zero or one | "0N" zero or more | "1N" one or more
# total = participation is mandatory ("must") for that entity.
REL = [
    ("1",  "SOURCE", "CLAIM", "makes", "1", "0N", [(280, 153), (440, 153)], False, True, None),
    ("2",  "CLAIM", "OBJECT", "is about", "0N", "1", [(506, 278), (506, 470)], True, False, None),
    ("3",  "CLAIM", "PARTY", "names as owner", "0N", "01", [(550, 100), (550, 50), (1610, 50), (1610, 790)], False, False, None),
    ("4",  "CLAIM", "EVENT", "dates", "0N", "01", [(660, 251), (780, 251), (780, 505), (840, 505)], False, False, None),
    ("5",  "CLAIM", "OWNERSHIP_PERIOD", "is evidence for", "0N", "0N", [(660, 153), (840, 153)], False, False, "stance"),
    ("6",  "OBJECT", "OWNERSHIP_PERIOD", "has", "1", "0N", [(660, 494), (720, 494), (720, 330), (890, 330), (890, 238)], False, True, None),
    ("7",  "PARTY", "OWNERSHIP_PERIOD", "owns in", "1", "0N", [(1510, 790), (1510, 149), (1060, 149)], False, True, None),
    ("8",  "OBJECT", "OBJECT", "is part of", "0N", "01", [(484, 588), (484, 625), (405, 625), (405, 564), (440, 564)], False, False, None),
    ("9",  "INSTITUTION", "OBJECT", "holds", "01", "0N", [(1380, 1098), (1380, 1230), (540, 1230), (540, 588)], False, False, None),
    ("10", "OBJECT", "LOCATION", "is kept at", "0N", "01", [(440, 505), (280, 505)], False, False, None),
    ("11", "LOCATION", "LOCATION", "lies within", "0N", "01", [(115, 470), (115, 420), (225, 420), (225, 470)], False, False, None),
    ("12", "OBJECT", "EVENT", "undergoes", "1", "0N", [(660, 535), (840, 535)], False, True, None),
    ("13", "EVENT", "OWNERSHIP_PERIOD", "starts", "01", "01", [(950, 470), (950, 238)], False, False, None),
    ("14", "EVENT", "OWNERSHIP_PERIOD", "ends", "01", "01", [(1016, 470), (1016, 238)], False, False, None),
    ("15a", "ACQUISITION", "PARTY", "transfers to", "0N", "1", [(1280, 819), (1430, 819)], True, False, None),
    ("15b", "ACQUISITION", "PARTY", "transfers from", "0N", "01", [(1280, 859), (1430, 859)], False, False, None),
    ("16a", "LOAN", "PARTY", "is lent by", "0N", "1", [(1020, 848), (1020, 920), (1470, 920), (1470, 888)], True, False, None),
    ("16b", "LOAN", "INSTITUTION", "is borrowed by", "0N", "1", [(980, 848), (980, 1000), (1260, 1000), (1260, 1040)], True, False, None),
    ("17", "LOAN", "EXHIBITION", "is shown at", "0N", "0N", [(890, 848), (890, 1040)], False, False, None),
    ("18", "CONSERVATOR", "RESTORATION", "carries out", "0N", "0N", [(1790, 1098), (1790, 1290), (650, 1290), (650, 888)], False, False, "role"),
    ("19", "EXHIBITION", "LOCATION", "is held at", "0N", "1", [(850, 1099), (140, 1099), (140, 568)], True, False, None),
    ("20", "EVENT", "LOCATION", "takes place at", "0N", "01", [(862, 588), (862, 650), (220, 650), (220, 568)], False, False, None),
    ("21", "INSTITUTION", "LOCATION", "is based at", "0N", "01", [(1260, 1098), (1260, 1260), (90, 1260), (90, 568)], False, False, None),
    ("22", "INSTITUTION", "EXHIBITION", "organises", "01", "0N", [(1225, 1069), (1070, 1069)], False, False, None),
]

# subtype hierarchies: supertype, circle centre, letter, total?, subtypes, bus y
ISA = [
    ("EVENT", (950, 690), "d", True, ["RESTORATION", "LOAN", "ACQUISITION"], 740),
    ("PARTY", (1555, 960), "o", False, ["INSTITUTION", "PERSON", "CONSERVATOR"], 1010),
]

CF_MARK = {"1": "ERmandOne", "01": "ERzeroToOne", "0N": "ERzeroToMany", "1N": "ERoneToMany"}
CHEN_CARD = {"1": "1", "01": "1", "0N": "N", "1N": "N"}
DY = 60            # everything shifts down to leave room for the title
CHEN_K = 1.4      # Chen page spreads the same layout out (diamonds need room)


# ---------------------------------------------------------------- geometry


def cf_geom():
    return {n: box(n) for n in ENT}


def chen_geom():
    """Chen page: same box sizes, positions spread out by CHEN_K so the diamonds fit."""
    return {n: (CHEN_K * x, CHEN_K * y, w, box(n)[3]) for n, (x, y, w, _a, _k) in ENT.items()}


def chen_route(s, t, pts, g):
    """Move a Crow's Foot route onto the spread-out Chen layout, keeping every segment orthogonal."""
    cf = cf_geom()
    P = [[CHEN_K * px, CHEN_K * py] for px, py in pts]

    def anchor(name, pt):
        x, y, _w, _h = cf[name]
        nx, ny, _, _ = g[name]
        return [nx + (pt[0] - x), ny + (pt[1] - y)]

    A, B = anchor(s, pts[0]), anchor(t, pts[-1])
    if len(P) == 2:
        if abs(A[0] - B[0]) < 0.5 or abs(A[1] - B[1]) < 0.5:
            return [tuple(A), tuple(B)]
        if abs(pts[0][1] - pts[1][1]) < 0.5:      # horizontal line that no longer lines up: add a jog
            mx = (A[0] + B[0]) / 2
            return [tuple(A), (mx, A[1]), (mx, B[1]), tuple(B)]
        my = (A[1] + B[1]) / 2
        return [tuple(A), (A[0], my), (B[0], my), tuple(B)]
    for end, nb, orig_end, orig_nb in ((A, 1, pts[0], pts[1]), (B, len(P) - 2, pts[-1], pts[-2])):
        if abs(orig_end[0] - orig_nb[0]) < 0.5:   # vertical first segment
            P[nb][0] = end[0]
        else:
            P[nb][1] = end[1]
    P[0], P[-1] = A, B
    return [tuple(p) for p in P]


def frac(g, name, pt):
    x, y, w, h = g[name]
    return (round(min(max((pt[0] - x) / w, 0), 1), 4), round(min(max((pt[1] - y) / h, 0), 1), 4))


def poly_point(pts, t=0.5):
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in segs]
    goal = sum(lens) * t
    for i, ((a, b), L) in enumerate(zip(segs, lens)):
        if goal <= L or i == len(segs) - 1:
            r = goal / L if L else 0
            return (a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r), i
        goal -= L


# ---------------------------------------------------------------- draw.io document


class Doc:
    def __init__(self, page, dy=DY):
        self.cells, self.page, self.n, self.dy = [], page, 0, dy

    def nid(self, p="c"):
        self.n += 1
        return f"{p}{self.n}"

    def vertex(self, cid, value, style, x, y, w, h, parent="1", fixed=False):
        oy = 0 if (parent != "1" or fixed) else self.dy
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(value)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x:.1f}" y="{y + oy:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')

    def edge(self, cid, value, style, src, tgt, pts):
        arr = "".join(f'<mxPoint x="{px:.1f}" y="{py + self.dy:.1f}"/>' for px, py in pts)
        geo = f'<Array as="points">{arr}</Array>' if pts else ""
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(value)}" style="{style}" edge="1" parent="1" '
            f'source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{geo}</mxGeometry></mxCell>')

    def label_on_edge(self, eid, text, pos, off):
        self.cells.append(
            f'<mxCell id="{self.nid("lbl")}" value="{escape(text)}" style="edgeLabel;html=1;align=center;'
            f'verticalAlign=middle;resizable=0;points=[];fontSize=12;fontStyle=1;fontColor={NAVY};'
            f'labelBackgroundColor=#ffffff;" vertex="1" connectable="0" parent="{eid}">'
            f'<mxGeometry x="{pos}" y="0" relative="1" as="geometry"><mxPoint x="{off[0]}" y="{off[1]}" as="offset"/>'
            f'</mxGeometry></mxCell>')

    def xml(self, w, h):
        return (f'<diagram id="{self.page.replace(" ", "_").replace("&apos;", "")}" name="{escape(self.page)}">'
                f'<mxGraphModel dx="{w}" dy="{h}" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
                f'fold="1" page="1" pageScale="1" pageWidth="{w}" pageHeight="{h}" background="#ffffff" math="0" shadow="0">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(self.cells)}</root></mxGraphModel></diagram>')


def mxfile(*pages):
    return ('<mxfile host="app.diagrams.net" agent="Museum Provenance build script" version="24.0.0">'
            + "".join(pages) + "</mxfile>")


def header(d, title, subtitle):
    d.vertex("title", title, f"text;html=1;fontSize=24;fontStyle=1;fontColor={NAVY};align=left;verticalAlign=top;",
             60, 14, 1400, 34, fixed=True)
    d.vertex("subtitle", subtitle, f"text;html=1;fontSize=13;fontColor={SLATE};align=left;verticalAlign=top;",
             60, 50, 1500, 22, fixed=True)


def legend(d, x, y, w, lines):
    d.vertex("legend", "<br>".join(lines),
             f"text;html=1;fontSize=12;fontColor={INK};align=left;verticalAlign=top;whiteSpace=wrap;"
             f"fillColor=#f8fafc;strokeColor=#cbd5e1;spacing=12;rounded=1;arcSize=2;", x, y, w,
             24 + sum(18 * max(1, -(-len(re.sub("<[^>]+>|&nbsp;", "x", l)) // int(w / 5.8))) for l in lines))


def isa(d, ids, g, scale=1.0):
    for sup, (cx, cy), letter, total, subs, bus in ISA:
        cx, cy, bus = cx * scale, cy * scale, bus * scale
        sx, sy, sw, sh = g[sup]
        cx = sx + sw / 2
        if scale != 1.0:
            top = max(g[s][1] for s in subs)
            cy = (sy + sh + min(g[s][1] for s in subs)) / 2
            bus = cy + 34
        cid = d.nid("isa")
        d.vertex(cid, letter, f"ellipse;whiteSpace=wrap;html=1;fontSize=14;fontStyle=1;fillColor=#ffffff;"
                 f"strokeColor={NAVY};fontColor={NAVY};strokeWidth=1.5;", cx - 16, cy - 16, 32, 32)
        st = (f"endArrow=none;html=1;rounded=0;strokeColor={NAVY};strokeWidth=1.5;"
              + ("shape=link;width=5;" if total else "")
              + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;")
        d.edge(d.nid("e"), "", st, ids[sup], cid, [])
        for s in subs:
            bx, by, bw, bh = g[s]
            mx = bx + bw / 2
            pts = [] if abs(mx - cx) < 1 else [(cx, bus), (mx, bus)]
            d.edge(d.nid("e"), "", f"endArrow=none;html=1;rounded=0;strokeColor={NAVY};strokeWidth=1.5;"
                   "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", cid, ids[s], pts)


def entity_colors(kind):
    if kind == "sub":
        return SUB_FILL, SUB_INK, NAVY
    if kind == "key":
        return TEAL, "#ffffff", TEAL
    return NAVY, "#ffffff", NAVY


# ---------------------------------------------------------------- Crow's Foot page


def crowsfoot():
    d = Doc("Crow's Foot")
    header(d, "Museum Provenance — conceptual E-R diagram (Crow's Foot)",
           "Sources make CLAIMS; OWNERSHIP_PERIOD is the museum's best reconstruction, linked to the claims as evidence. "
           "Conceptual model: no foreign keys.")
    g, ids = cf_geom(), {}
    for name, (x, y, w, attrs, kind) in ENT.items():
        h = g[name][3]
        cid = "ent_" + name.lower()
        ids[name] = cid
        fill, font, stroke = entity_colors(kind)
        d.vertex(cid, name, f"swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize={HEAD};horizontalStack=0;"
                 "resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=0;marginBottom=0;html=1;"
                 f"fillColor={fill};swimlaneFillColor=#ffffff;fontColor={font};strokeColor={stroke};strokeWidth=1.5;"
                 "rounded=1;arcSize=5;fontSize=13;", x, y, w, h)
        for i, a in enumerate(attrs):
            ident = i == 0 and kind != "sub"
            d.vertex(f"{cid}_a{i}", a, "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
                     f"spacingLeft=10;spacingRight=4;overflow=hidden;rotatable=0;fontSize=11;fontColor={INK};"
                     + ("fontStyle=5;" if ident else ""), 0, HEAD + i * ROW + 2, w, ROW, parent=cid)

    for num, s, t, verb, sc, tc, pts, s_tot, t_tot, rattr in REL:
        ex, ey = frac(g, s, pts[0])
        nx, ny = frac(g, t, pts[-1])
        label = f"{verb} {{{rattr}}}" if rattr else verb
        d.edge(f"rel{num}", label,
               f"edgeStyle=none;html=1;rounded=0;jumpStyle=arc;jumpSize=12;strokeColor={LINE};strokeWidth=1.3;"
               f"startArrow={CF_MARK[sc]};endArrow={CF_MARK[tc]};startFill=0;endFill=0;startSize=13;endSize=13;"
               f"fontSize=11;fontColor={INK};labelBackgroundColor=#ffffff;"
               f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;entryX={nx};entryY={ny};entryDx=0;entryDy=0;",
               ids[s], ids[t], [(px, py) for px, py in pts[1:-1]])
    isa(d, ids, g)
    legend(d, 1700, 110, 250, [
        "<b>Reading the line ends</b>",
        "<b>||</b>&nbsp; exactly one (must)",
        "<b>o|</b>&nbsp; zero or one (may)",
        "<b>o&lt;</b> zero or more (may, many)",
        "Read an end from the entity at the other end: <i>each CLAIM is made by exactly one SOURCE</i>.",
        "",
        "<b>Subtypes</b>",
        "<b>d</b> disjoint: an EVENT is exactly one kind; the double line means every event is one of them.",
        "<b>o</b> overlapping: a person can also be a conservator. FAMILY is a party_type value, not a subtype.",
        "",
        "<b>Other marks</b>",
        "<u>underlined</u> = identifier",
        "{stance}, {role} = attribute of an M:N relationship",
        "<span style='color:#0f766e'><b>teal</b></span> = the key idea (CLAIM)",
    ])
    return d.xml(1980, 1420)


# ---------------------------------------------------------------- Chen page


CHEN_POS = {"11": (1, 0.5), "13": (0, 0.36), "14": (0, 0.64), "15a": (0, 0.27), "15b": (0, 0.73)}  # (segment, fraction)


def longest_segment(P):
    i = max(range(len(P) - 1), key=lambda k: abs(P[k + 1][0] - P[k][0]) + abs(P[k + 1][1] - P[k][1]))
    return i, 0.5


def chen():
    d = Doc("Chen")
    header(d, "Museum Provenance — conceptual E-R diagram (Chen notation)",
           "Rectangles = entities (attributes listed inside, identifier underlined) · diamonds = relationships · "
           "ovals = relationship attributes · 1 / N / M = cardinality · double line = total participation (must)")
    g, ids = chen_geom(), {}
    for name, (x, y, w, attrs, kind) in ENT.items():
        bx, by, bw, bh = g[name]
        cid = "ent_" + name.lower()
        ids[name] = cid
        fill, font, stroke = entity_colors(kind)
        rows = "".join(("<u>%s</u>" % escape(a) if (i == 0 and kind != "sub") else escape(a)) + "<br>"
                       for i, a in enumerate(attrs))
        value = (f'<div style="background:{fill};color:{font};font-weight:bold;font-size:13px;height:{HEAD}px;'
                 f'line-height:{HEAD}px">{escape(name)}</div><div style="text-align:left;padding:3px 10px;'
                 f'font-size:11px;color:{INK};line-height:{ROW}px">{rows}</div>')
        d.cells.append(
            f'<mxCell id="{cid}" value="{escape(value)}" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;'
            f'align=center;spacing=0;fillColor=#ffffff;strokeColor={stroke};strokeWidth=1.5;overflow=fill;" '
            f'vertex="1" parent="1"><mxGeometry x="{bx:.1f}" y="{by + d.dy:.1f}" width="{bw}" height="{bh}" '
            f'as="geometry"/></mxCell>')

    for num, s, t, verb, sc, tc, pts, s_tot, t_tot, rattr in REL:
        P = chen_route(s, t, pts, g)
        seg, fr = CHEN_POS.get(num, longest_segment(P))
        seg = min(seg, len(P) - 2)
        a, b = P[seg], P[seg + 1]
        mx, my = a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr
        horiz = abs(a[1] - b[1]) < 0.5
        dw, dh = 7.4 * len(verb) + 40, 50
        rid = f"rel{num}"
        d.vertex(rid, verb, f"rhombus;whiteSpace=wrap;html=1;fontSize=11;fillColor=#ffffff;strokeColor={LINE};"
                 f"fontColor={INK};strokeWidth=1.3;", mx - dw / 2, my - dh / 2, dw, dh)
        first = P[:seg + 1] + [(mx, my)]
        second = [(mx, my)] + P[seg + 1:]
        cs, ct = CHEN_CARD[sc], CHEN_CARD[tc]
        if cs == ct == "N":
            cs = "M"
        for side, chain, ent, total, lbl in (("s", first, s, s_tot, cs), ("t", list(reversed(second)), t, t_tot, ct)):
            bx, by, bw, bh = g[ent]
            ex = round(min(max((chain[0][0] - bx) / bw, 0), 1), 4)
            ey = round(min(max((chain[0][1] - by) / bh, 0), 1), 4)
            # the half-edge runs entity -> diamond; enter the diamond on the side facing the entity
            px, py = chain[-2]
            if horiz:
                entry = f"entryX={0 if px < mx else 1};entryY=0.5;"
            else:
                entry = f"entryX=0.5;entryY={0 if py < my else 1};"
            d.edge(f"{rid}{side}", "", "edgeStyle=none;html=1;rounded=0;jumpStyle=arc;jumpSize=12;endArrow=none;"
                   f"startArrow=none;strokeColor={LINE};strokeWidth=1.3;" + ("shape=link;width=4;" if total else "")
                   + f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;" + entry + "entryDx=0;entryDy=0;",
                   ids[ent], rid, chain[1:-1])
            # cardinality number: just outside the entity, beside the line
            nxt = chain[1]
            vx, vy = nxt[0] - chain[0][0], nxt[1] - chain[0][1]
            L = max(abs(vx) + abs(vy), 1)
            vertical = abs(vy) > abs(vx)
            lx = chain[0][0] + vx / L * 15 + (11 if vertical else 0)
            ly = chain[0][1] + vy / L * 15 - (0 if vertical else 11)
            d.vertex(d.nid("card"), lbl, f"text;html=1;fontSize=13;fontStyle=1;fontColor={TEAL};align=center;"
                     "verticalAlign=middle;", lx - 8, ly - 9, 16, 18)
        if rattr:
            oid = d.nid("attr")
            ox, oy = (mx - 36, my - 72) if horiz else (mx + dw / 2 + 16, my - 15)
            d.vertex(oid, rattr, f"ellipse;whiteSpace=wrap;html=1;fontSize=11;fillColor=#ffffff;strokeColor={LINE};"
                     f"fontColor={INK};", ox, oy, 72, 30)
            d.edge(d.nid("e"), "", f"endArrow=none;html=1;strokeColor={LINE};", oid, rid, [])
    isa(d, ids, g, scale=CHEN_K)
    legend(d, CHEN_K * 1700 - 40, 140, 360, [
        "<b>Reading Chen</b>",
        "ENTITY — ⟨relationship⟩ — ENTITY, read with the numbers: <i>1 SOURCE makes N CLAIMs</i>.",
        "<b>1 / N / M</b> = cardinality on each side; the number sits next to the entity it counts.",
        "<b>Double line</b> = total participation (must), e.g. every CLAIM must be made by a SOURCE.",
        "<b>d</b> disjoint, <b>o</b> overlapping subtypes. Underlined = identifier.",
        "Attributes are listed inside each rectangle instead of one oval each, so the relationships stay readable.",
    ])
    return d.xml(int(1980 * CHEN_K), int(1420 * CHEN_K))


# ---------------------------------------------------------------- Mermaid


def mermaid():
    M = {"1": ("||", "||"), "01": ("|o", "o|"), "0N": ("}o", "o{"), "1N": ("}|", "|{")}
    out = ["%% Museum Provenance - conceptual E-R diagram (Mermaid, Crow's Foot style).",
           "%% Paste into https://mermaid.live . Subtypes are shown as 'is a' links (Mermaid has no ISA symbol).",
           "erDiagram"]
    for num, s, t, verb, sc, tc, pts, s_tot, t_tot, rattr in REL:
        lbl = f"({num}) {verb}" + (f" [{rattr}]" if rattr else "")
        out.append(f'    {s} {M[sc][0]}--{M[tc][1]} {t} : "{lbl}"')
    for sup, _c, letter, total, subs, _b in ISA:
        for sb in subs:
            out.append(f'    {sup} ||--o| {sb} : "is a ({"disjoint" if letter == "d" else "overlapping"})"')
    for name, (_x, _y, _w, attrs, kind) in ENT.items():
        out.append(f"    {name} {{")
        for i, a in enumerate(attrs):
            key = " PK" if i == 0 and kind != "sub" else ""
            if " – " in a:  # a year range = two integer attributes
                lo, hi = a.split(" – ")
                out.append(f'        int {lo} "earliest possible year"')
                out.append(f'        int {hi} "latest possible year"')
                continue
            nm = a.split(" ")[0]
            typ = "int" if nm.endswith(("_id", "year", "_value", "amount")) else (
                "date" if nm.endswith("_date") else "string")
            rest = a[len(nm):].strip().strip("()")
            note = f' "{rest}"' if rest else ""
            out.append(f"        {typ} {nm}{key}{note}")
        out.append("    }")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cf, ch = crowsfoot(), chen()
    files = {"er_diagram.drawio": mxfile(cf, ch), "er_diagram_crowsfoot.drawio": mxfile(cf),
             "er_diagram_chen.drawio": mxfile(ch), "er_diagram.mmd": mermaid()}
    for fname, body in files.items():
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
            f.write(body)
    print("written:", ", ".join(files), "->", OUT)
