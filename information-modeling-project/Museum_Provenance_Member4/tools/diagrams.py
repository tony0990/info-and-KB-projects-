"""Generate Member 4 diagrams (PNG) plus the editable draw.io source.

Run: python tools/diagrams.py   (needs matplotlib)
One model definition drives every notation, so Chen, Crow's Foot and the
logical diagrams cannot silently disagree.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "diagrams")
os.makedirs(OUT, exist_ok=True)

NAVY, TEAL, GREY, LIGHT, GOLD, RED = "#1f3a5f", "#0f766e", "#64748b", "#eef4f8", "#b45309", "#b91c1c"
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["svg.fonttype"] = "path"


def save(fig, name):
    fig.savefig(os.path.join(OUT, f"{name}.png"), dpi=200, bbox_inches="tight")
    fig.savefig(os.path.join(OUT, f"{name}.svg"), bbox_inches="tight")  # vector copy for slides/PDFs
    plt.close(fig)
    print("wrote", name)


def canvas(w=14, h=8, title=""):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    if title:
        ax.text(50, 97, title, ha="center", va="top", fontsize=15,
                fontweight="bold", color=NAVY)
    return fig, ax


def entity(ax, x, y, w, h, label, face="white", edge=NAVY, fs=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4",
                                facecolor=face, edgecolor=edge, lw=1.8))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=fs, fontweight="bold", color=NAVY)


def diamond(ax, cx, cy, w, h, label, fs=8.5):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#fff7ed",
                         edgecolor=GOLD, lw=1.6))
    ax.text(cx, cy, label, ha="center", va="center", fontsize=fs, color="#7c2d12")


def line(ax, p1, p2, label="", lx=None, ly=None, fs=9):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=GREY, lw=1.4, zorder=0)
    if label:
        ax.text(lx if lx is not None else (p1[0] + p2[0]) / 2,
                ly if ly is not None else (p1[1] + p2[1]) / 2,
                label, ha="center", va="center", fontsize=fs, fontweight="bold",
                color=NAVY, bbox=dict(facecolor="white", edgecolor="none", pad=1.5))


def attr(ax, cx, cy, label, fs=7.5):
    ax.add_patch(Ellipse((cx, cy), 13, 6.5, facecolor=LIGHT, edgecolor=TEAL, lw=1.1))
    ax.text(cx, cy, label, ha="center", va="center", fontsize=fs, color=NAVY)


# ---------------------------------------------------------------- Chen
def chen():
    fig, ax = canvas(15, 8.5, "Member 4 — Conceptual E-R diagram (Chen notation)")
    entity(ax, 2, 62, 16, 11, "SOURCE")
    entity(ax, 42, 60, 16, 14, "CLAIM", face="#fef3c7", edge=GOLD)
    entity(ax, 82, 62, 16, 11, "OBJECT")
    entity(ax, 82, 26, 16, 11, "PARTY")
    entity(ax, 42, 12, 16, 11, "EVENT")
    entity(ax, 2, 24, 20, 11, "OWNERSHIP_\nPERIOD")

    def double(p1, p2):
        for d in (-0.7, 0.7):
            line(ax, (p1[0], p1[1] + d), (p2[0], p2[1] + d))

    def card(x, y, t):
        ax.text(x, y, t, ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)

    # every line ends on a diamond corner or an entity edge
    line(ax, (18, 67), (22.5, 67)); double((37.5, 67), (41.6, 67))
    double((58.4, 67), (62.5, 67)); line(ax, (77.5, 67), (82, 67))
    card(20, 70, "1"); card(40, 70, "N"); card(60, 70, "N"); card(80, 70, "1")
    line(ax, (58, 61), (70, 43.5)); line(ax, (78, 38), (81.6, 33))
    card(62, 52, "N"); card(81.5, 39, "1")
    line(ax, (50, 59.6), (50, 45.5)); line(ax, (50, 34.5), (50, 23.4))
    card(52, 55, "N"); card(52, 27, "1")
    line(ax, (42, 61), (30, 48)); line(ax, (21.5, 42), (12, 35.4))
    card(38, 53.5, "M"); card(13, 39, "N")
    diamond(ax, 30, 67, 15, 11, "makes\n#1")
    diamond(ax, 70, 67, 15, 11, "is about\n#2")
    diamond(ax, 70, 38, 16, 11, "names as\nowner #3")
    diamond(ax, 50, 40, 15, 11, "dates\n#4")
    diamond(ax, 30, 42, 17, 12, "is evidence\nfor #5")
    attr(ax, 35, 85, "confidence"); attr(ax, 50, 87, "year ranges"); attr(ax, 65, 85, "wording")
    line(ax, (45, 74.4), (37, 82)); line(ax, (50, 74.4), (50, 83.7)); line(ax, (55, 74.4), (63, 82))
    attr(ax, 30, 22, "stance"); line(ax, (30, 36), (30, 25.3))
    ax.text(50, 3, "Double line = every CLAIM must take part. CLAIM is what sources say, kept apart from what the museum concludes.",
            ha="center", fontsize=10, color=GREY)
    save(fig, "member4_chen")


# ------------------------------------------------------------ Crow's Foot
def table_box(ax, x, y, w, title, rows, title_color=NAVY):
    rh, th = 4.6, 6.5
    h = th + rh * len(rows)
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=NAVY, lw=1.5))
    ax.add_patch(Rectangle((x, y + h - th), w, th, facecolor=title_color, edgecolor=title_color))
    ax.text(x + w / 2, y + h - th / 2, title, ha="center", va="center",
            fontsize=10.5, fontweight="bold", color="white")
    for i, r in enumerate(rows):
        yy = y + h - th - rh * (i + 0.5)
        ax.text(x + 1.2, yy, r, ha="left", va="center", fontsize=8.3, color=NAVY)
        if i and r:
            ax.plot([x, x + w], [yy + rh / 2, yy + rh / 2], color="#e2e8f0", lw=0.8)
    return h


def end(ax, x, y, d, kind):
    """Crow's Foot symbol at an entity edge (x, y); d = +1 if the line leaves rightwards."""
    def seg(a, b):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=NAVY, lw=1.5)
    def bar(dx):
        seg((x + d * dx, y - 1.6), (x + d * dx, y + 1.6))
    def ring(dx):
        ax.add_patch(Ellipse((x + d * dx, y), 1.3, 2.2, facecolor="white", edgecolor=NAVY, lw=1.5, zorder=3))
    if kind == "one":
        bar(1.0); bar(2.0)
    elif kind == "zero_one":
        bar(1.0); ring(2.8)
    else:  # zero or many
        for dy in (-1.6, 0, 1.6):
            seg((x, y + dy), (x + d * 2.2, y))
        ring(3.2)


def crowsfoot():
    fig, ax = canvas(15, 9, "Member 4 — Crow's Foot diagram (relationships #1-#5)")
    table_box(ax, 2, 52, 24, "SOURCE",
              ["source_id (identifier)", "title", "source_type", "author / pub_year",
               "reference", "reliability"])
    table_box(ax, 38, 14, 26, "CLAIM",
              ["claim_id (identifier)", "claim_type", "start_from / start_to",
               "end_from / end_to", "confidence", "wording", "page_ref",
               "", "", "", "", "", ""], title_color=GOLD)
    table_box(ax, 76, 64, 22, "OBJECT", ["object_id (identifier)", "accession_no", "title"])
    table_box(ax, 76, 37, 22, "PARTY", ["party_id (identifier)", "name", "party_type"])
    table_box(ax, 76, 8, 22, "EVENT", ["event_id (identifier)", "event_type", "year_from / year_to"])
    table_box(ax, 2, 12, 24, "OWNERSHIP_PERIOD",
              ["period_id (identifier)", "year ranges", "is_ongoing", "certainty"])
    for y, x1, x2, left, right, label in [
            (73, 26, 38, "one", "many", "makes #1"),
            (73, 64, 76, "many", "one", "is about #2"),
            (47, 64, 76, "many", "zero_one", "names as owner #3"),
            (18, 64, 76, "many", "zero_one", "dates #4"),
            (27, 26, 38, "many", "many", "evidence #5\n(stance)")]:
        line(ax, (x1, y), (x2, y))
        end(ax, x1, y, 1, left); end(ax, x2, y, -1, right)
        ax.text((x1 + x2) / 2, y + (5.5 if "\n" in label else 3.5), label, ha="center", va="center",
                fontsize=9, color=NAVY)
    ax.text(50, 3, "A claim either names an owner (#3) or dates an event (#4), never both.",
            ha="center", fontsize=10, color=GREY)
    save(fig, "member4_crowsfoot")


# --------------------------------------------------------------- Logical
def logical():
    fig, ax = canvas(15, 8, "Member 4 — Logical model (SOURCE, CLAIM, PERIOD_EVIDENCE)")
    table_box(ax, 3, 48, 28, "source",
              ["source_id  PK", "title  NOT NULL", "source_type  CHECK",
               "author", "pub_year", "reference",
               "reliability  CHECK HIGH/MEDIUM/LOW"])
    table_box(ax, 37, 30, 30, "claim",
              ["claim_id  PK", "source_id  FK -> source",
               "object_id  FK -> museum_object",
               "claim_type  CHECK OWNERSHIP/EVENT",
               "owner_party_id  FK -> party (opt.)",
               "event_id  FK -> event (opt., same object)",
               "start_from / start_to", "end_from / end_to",
               "confidence  CHECK (4 levels) NOT NULL",
               "wording / page_ref",
               "CHECK exactly one target"], title_color=GOLD)
    table_box(ax, 73, 48, 25, "period_evidence",
              ["period_id  PK, FK", "claim_id  PK, FK",
               "stance  CHECK SUPPORTS/", "        CONTRADICTS"], title_color=TEAL)
    table_box(ax, 73, 16, 25, "ownership_period",
              ["period_id  PK", "object_id  FK", "owner_id  FK",
               "year ranges / certainty"])
    line(ax, (31, 72), (37, 72), "1:N", 34, 75)
    line(ax, (67, 66), (73, 62), "1:N", 70, 67)
    line(ax, (85, 48), (85, 41), "N:1", 88, 44.5)
    ax.text(50, 6, "3NF: source facts live in source, claim facts in claim, stance depends on the (period, claim) pair.",
            ha="center", fontsize=10.5, color=GREY)
    save(fig, "logical_source_claim")


# ---------------------------------------------------------- Vase claims
def vase():
    fig, ax = plt.subplots(figsize=(13, 6.3))
    claims = [
        ("#11 Weber inventory: Weber family\nuntil 1915-1925, CERTAIN", 1905, 1925, None, TEAL),
        ("#1 Lepke catalogue: Kaufmann\n1935-1938, PROBABLE", 1935, 1938, (1935, 1938), NAVY),
        ("#4 Kaufmann letter: Kaufmann\n1937-1938, DOUBTFUL", 1937, 1938, (1937, 1938), NAVY),
        ("#2 Kaufmann letter: Becker\n1936-1939, POSSIBLE", 1936, 1939, (1936, 1939), RED),
        ("#3 State inventory: German Reich\n1938-1939, CERTAIN", 1938, 1939, (1938, 1939), GOLD),
        ("#13 Oral interview: Hartmann\n1952-1960, POSSIBLE", 1952, 1960, (1952, 1960), GREY),
    ]
    for i, (label, a, b, core, color) in enumerate(claims):
        y = len(claims) - i
        ax.barh(y, b - a, left=a, height=0.55, color=color, alpha=0.25)
        if core:
            ax.barh(y, core[1] - core[0], left=core[0], height=0.55, color=color, alpha=0.9)
        ax.text(1903, y, label, ha="right", va="center", fontsize=16, color=NAVY)
    ax.axvline(1935, color=RED, ls="--", lw=1.3)
    ax.axvline(1937, color=RED, ls="--", lw=1.3)
    ax.text(1936, len(claims) + 0.8, "sale: 1935 or 1937?", ha="center",
            fontsize=15, fontweight="bold", color=RED)
    ax.set_xlim(1904, 1964); ax.set_ylim(0.3, len(claims) + 1.15)
    ax.set_yticks([])
    ax.tick_params(axis="x", labelsize=13)
    ax.set_xlabel("Year  (dark = definite core; light = start unknown)", fontsize=13, color=GREY)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color="#e2e8f0", lw=0.7)
    fig.tight_layout()
    save(fig, "vase_claims")


# ---------------------------------------------------------- Core overlap
def core():
    fig, axes = plt.subplots(2, 1, figsize=(13, 6.3), sharex=True)
    panels = [
        (axes[0], [("#1 Kaufmann\n1935-1938", 1935, 1938, NAVY), ("#2 Becker\n1936-1939", 1936, 1939, RED)],
         "Different owners, cores overlap 1936-1938  ->  Q3 reports the pair"),
        (axes[1], [("#9 Becker\n1930-1936", 1930, 1936, NAVY), ("#10 City Museum\n1936-1950", 1936, 1950, TEAL)],
         "Plate handover in 1936  ->  strict <, Q3 stays silent"),
    ]
    for ax, bars, title in panels:
        for y, (label, a, b, color) in zip((2, 1), bars):
            ax.barh(y, b - a, left=a, height=0.5, color=color)
        ax.set_yticks([2, 1]); ax.set_yticklabels([b[0] for b in bars], fontsize=16)
        ax.set_title(title, fontsize=15, color=TEAL, loc="left")
        ax.set_xlim(1928, 1952); ax.set_ylim(0.4, 2.6)
        ax.tick_params(axis="x", labelsize=13)
        ax.grid(axis="x", color="#e2e8f0", lw=0.7)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[0].axvspan(1936, 1938, color=GOLD, alpha=0.3)
    axes[1].axvline(1936, color=GOLD, ls="--", lw=1.6)
    axes[1].set_xlabel("Year", fontsize=13, color=GREY)
    fig.tight_layout()
    save(fig, "core_overlap")


def drawio():
    cells = []
    def node(i, label, x, y, w, h, style):
        cells.append(f'<mxCell id="{i}" value="{label}" style="{style};whiteSpace=wrap;html=1" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    for i, label, x, y in [("source", "SOURCE", 40, 100), ("claim", "CLAIM", 460, 100), ("object", "OBJECT", 880, 100),
                           ("party", "PARTY", 880, 360), ("event", "EVENT", 460, 500), ("period", "OWNERSHIP_PERIOD", 40, 360)]:
        node(i, label, x, y, 160, 60, "fontStyle=1")
    for i, label, x, y in [("r1", "makes #1", 260, 100), ("r2", "is about #2", 690, 100), ("r3", "names as owner #3", 690, 260),
                           ("r4", "dates #4", 480, 320), ("r5", "is evidence for #5", 260, 260)]:
        node(i, label, x, y, 120, 70, "rhombus")
    for i, label, x, y, to in [("a1", "confidence", 340, 10, "claim"), ("a2", "year ranges", 480, 0, "claim"),
                               ("a3", "wording", 620, 10, "claim"), ("a4", "stance", 270, 400, "r5")]:
        node(i, label, x, y, 100, 40, "ellipse")
        cells.append(f'<mxCell id="l{i}" style="endArrow=none;html=1" edge="1" parent="1" source="{i}" target="{to}">'
                     '<mxGeometry relative="1" as="geometry"/></mxCell>')
    for n, (a, b, card, total) in enumerate([("source", "r1", "1", False), ("claim", "r1", "N", True),
            ("claim", "r2", "N", True), ("object", "r2", "1", False), ("claim", "r3", "N", False), ("party", "r3", "1", False),
            ("claim", "r4", "N", False), ("event", "r4", "1", False), ("claim", "r5", "M", False), ("period", "r5", "N", False)]):
        style = "endArrow=none;html=1" + (";shape=link" if total else "")
        cells.append(f'<mxCell id="e{n}" value="{card}" style="{style}" edge="1" parent="1" source="{a}" target="{b}">'
                     '<mxGeometry relative="1" as="geometry"/></mxCell>')
    xml = ('<mxfile host="app.diagrams.net"><diagram name="Member 4 ER"><mxGraphModel grid="1" gridSize="10" page="1" '
           'pageWidth="1169" pageHeight="827"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
           + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
    open(os.path.join(OUT, "member4_er.drawio"), "w").write(xml)
    print("wrote member4_er.drawio")


if __name__ == "__main__":
    chen(); crowsfoot(); logical(); vase(); core(); drawio()
