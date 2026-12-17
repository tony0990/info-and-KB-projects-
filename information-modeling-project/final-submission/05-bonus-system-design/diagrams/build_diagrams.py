#!/usr/bin/env python3
"""Draw the three bonus diagrams (architecture, design patterns, critical-flow sequence).

Run: python build_diagrams.py   (needs matplotlib)
Writes architecture, patterns and sequence as .svg (vector) and .png (300 dpi) next to this file.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

OUT = Path(__file__).resolve().parent
NAVY, TEAL, PURPLE, ORANGE = "#1F3A5F", "#1A7F8A", "#6B4FA0", "#C8701E"
BEIGE, LIGHT, PALE, GREY, RED = "#F3EAD8", "#EEF3F7", "#F8FAFC", "#5B6B7B", "#B3261E"
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["svg.fonttype"] = "path"  # text as outlines: the SVG looks the same everywhere


def save(fig, name):
    """Vector SVG (used in Word/PDF, sharp at any zoom) plus a 300-dpi PNG fallback."""
    fig.savefig(OUT / f"{name}.svg")
    fig.savefig(OUT / f"{name}.png", dpi=300)


def canvas(w, h, inches_w):
    fig = plt.figure(figsize=(inches_w, inches_w * h / w))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text="", fc=LIGHT, ec=NAVY, tc="black", fs=10, bold=False, lw=1.6, ls="-", r=0.6, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
                fontweight="bold" if bold else "normal", zorder=z + 1, linespacing=1.25)


def arrow(ax, p, q, color=NAVY, dashed=False, style="-|>", lw=1.5, ms=13, rad=0.0, z=3, fc=None):
    a = FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
                        linestyle=(0, (5, 3)) if dashed else "-", zorder=z,
                        connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0)
    if fc:
        a.set_facecolor(fc)
    ax.add_patch(a)


def line(ax, pts, color=NAVY, dashed=False, lw=1.5, z=3):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=(0, (5, 3)) if dashed else "-", zorder=z, solid_capstyle="butt")


def label(ax, x, y, text, fs=8, color=NAVY, ha="center", va="center", bg="white", style="normal", z=6):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va, zorder=z, style=style, linespacing=1.2,
            bbox=dict(fc=bg, ec="none", pad=1.2) if bg else None)


# ----------------------------------------------------------------------------- architecture
def architecture():
    W, H = 100, 72
    fig, ax = canvas(W, H, 16)
    ax.text(50, 69.3, "Museum Provenance — system architecture", ha="center", va="center",
            fontsize=19, fontweight="bold", color=NAVY)

    # clients
    clients = ["Public provenance\nportal (web)", "Curator console\n(web)", "Registrar app\n(mobile)", "Admin console\n(web)"]
    for i, t in enumerate(clients):
        box(ax, 4 + i * 24, 58.5, 20, 6, t, fc=BEIGE, fs=11)
    gw_x0, gw_x1 = 33, 67
    for i in range(4):
        cx = 14 + i * 24
        tx = gw_x0 + 6 + i * (gw_x1 - gw_x0 - 12) / 3
        arrow(ax, (cx, 58.5), (tx, 53.2))
    label(ax, 50, 56.4, "HTTPS / REST + OIDC token", fs=8.5)

    # gateway row
    box(ax, 3, 47, 18, 6, "Redis cache\npublic timelines", fs=10.5)
    box(ax, gw_x0, 47, gw_x1 - gw_x0, 6, "API GATEWAY\nrouting · auth check · rate limit", fc=NAVY, tc="white", fs=12, bold=True)
    box(ax, 79, 47, 18, 6, "Identity provider\n(OIDC)", fs=10.5)
    arrow(ax, (gw_x0, 50), (21, 50))
    label(ax, 27, 51.6, "cached\ntimeline", fs=8)
    arrow(ax, (gw_x1, 50), (79, 50))
    label(ax, 73, 51.6, "verify\ntoken", fs=8)

    # services (ordered so that every synchronous service-to-service call is between neighbours)
    cols = [("COLLECTION\nCATALOG", "museum_object\nlocation", "objects,\nfragments"),
            ("PROVENANCE\nEVIDENCE", "source, claim,\nperiod_evidence", "sources,\nclaims"),
            ("PARTIES &\nOWNERSHIP", "party, person, institution,\nconservator,\nownership_period", "owners,\nperiods"),
            ("EVENTS &\nCONSERVATION", "event, acquisition,\nrestoration,\nrestoration_conservator", "acquisitions,\nrestorations"),
            ("EXHIBITIONS\n& LOANS", "exhibition, loan,\nloan_exhibition", "loans,\nexhibitions")]
    xs = [2 + i * 20 for i in range(5)]
    sw = 15
    bus_y = 44.2
    line(ax, [(50, 47), (50, bus_y)])
    line(ax, [(xs[0] + sw / 2, bus_y), (xs[4] + sw / 2, bus_y)])
    for x, (name, tables, route) in zip(xs, cols):
        cx = x + sw / 2
        ax.add_patch(FancyBboxPatch((x - 0.5, 24.6), sw + 1.0, 17.2, boxstyle="round,pad=0,rounding_size=0.8",
                                    fc=PALE, ec=GREY, lw=1, ls=(0, (2, 2)), zorder=1))
        arrow(ax, (cx, bus_y), (cx, 40.6))
        label(ax, cx + 0.5, 43.0, route.replace("\n", " "), fs=7, ha="left", bg=None)
        box(ax, x, 34.5, sw, 6, name, fc=TEAL, ec=NAVY, tc="white", fs=11)
        box(ax, x, 25.5, sw, 6.4, "SQL Server DB\n" + tables, fc="white", ec=TEAL, fs=8.2)
        arrow(ax, (cx, 34.5), (cx, 31.9))
        label(ax, cx + 0.5, 33.2, "SQL (own DB only)", fs=7, ha="left", bg=None, color=GREY)
    ax.text(xs[0] - 0.2, 41.2, "service boundary", fontsize=6.5, color=GREY, va="center", style="italic")

    # synchronous calls between neighbouring services
    def side_call(i_from, i_to, text):
        y = 37.5
        x_from = xs[i_from] if i_from > i_to else xs[i_from] + sw
        x_to = xs[i_to] + sw if i_from > i_to else xs[i_to]
        arrow(ax, (x_from, y), (x_to, y))
        label(ax, (x_from + x_to) / 2, y + 1.9, text, fs=6.8, bg="white")
    side_call(1, 0, "object\nexists?")
    side_call(1, 2, "owner,\nperiods?")
    side_call(4, 3, "create\nbase event")

    # synchronous calls to external systems, placed under their caller
    box(ax, 1.6, 17, 8.4, 4.6, "Maps /\ngeocoding", fs=8.5)
    arrow(ax, (5.8, 24.6), (5.8, 21.6))
    label(ax, 6.3, 23.1, "geocode", fs=7, ha="left", bg=None)
    box(ax, 21.6, 17, 8.4, 4.6, "Object storage\nsource scans,\nobject photos", fs=7.8)
    arrow(ax, (25.8, 24.6), (25.8, 21.6))
    label(ax, 26.3, 23.1, "store scan", fs=7, ha="left", bg=None)

    # broker, publish/subscribe
    box(ax, 2, 8.5, 96, 5.2, "MESSAGE BROKER (async)   ClaimAdded · ContradictionDetected · OwnershipPeriodRevised · "
        "FragmentRegistered · LoanApproved · RestorationCompleted", fc=PURPLE, tc="white", fs=10)
    events = ["FragmentRegistered", "ClaimAdded,\nContradiction-\nDetected", "OwnershipPeriod-\nRevised",
              "Restoration-\nCompleted", "LoanApproved"]
    for i, (x, ev) in enumerate(zip(xs, events)):
        px = x + sw - 4.8 if i < 2 else x + sw / 2
        arrow(ax, (px, 24.6), (px, 13.7), color=PURPLE, dashed=True, style="<|-|>")
        label(ax, px + 0.6, 19.2, ev, fs=7, ha="left", color=PURPLE, bg=None)

    # subscribers that are external systems
    box(ax, 30, 0.8, 18, 5, "E-mail service\ncontradiction alerts,\nloan notices", fs=8.5)
    box(ax, 52, 0.8, 18, 5, "Audit log store\nwho changed what", fs=8.5)
    arrow(ax, (39, 8.5), (39, 5.8), color=PURPLE, dashed=True)
    arrow(ax, (61, 8.5), (61, 5.8), color=PURPLE, dashed=True)
    label(ax, 39.6, 7.1, "send alert", fs=7, ha="left", color=PURPLE, bg=None)
    label(ax, 61.6, 7.1, "audit entries", fs=7, ha="left", color=PURPLE, bg=None)

    # legend + note
    line(ax, [(74, 5.2), (79, 5.2)])
    ax.text(79.8, 5.2, "synchronous (REST / SQL, caller waits)", fontsize=8, va="center")
    line(ax, [(74, 2.6), (79, 2.6)], color=PURPLE, dashed=True)
    ax.text(79.8, 2.6, "asynchronous (event via broker,\ncaller does not wait)", fontsize=8, va="center")
    ax.text(2, 3.3, "No payment system: nothing is sold in this story;\nacquisition prices are recorded data, "
            "not transactions.", fontsize=7.5, color=GREY, style="italic", va="center")
    save(fig, "architecture")
    plt.close(fig)


# ----------------------------------------------------------------------------- patterns
def uml(ax, x, y_top, w, name, members, stereotype=None, abstract=False, fc=LIGHT, fs=8.5):
    """UML class box; returns (x, y_bottom, w, h)."""
    head = 2.6 if stereotype else 1.9
    body = 0.2 + 1.35 * len(members) if members else 0
    h = head + body
    y = y_top - h
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=NAVY, lw=1.4, zorder=2))
    ax.plot([x, x + w], [y_top - head] * 2, color=NAVY, lw=1, zorder=3)
    title_y = y_top - head / 2
    if stereotype:
        ax.text(x + w / 2, y_top - 0.75, stereotype, ha="center", va="center", fontsize=fs - 1.5, color=GREY, zorder=4)
        title_y = y_top - 1.8
    ax.text(x + w / 2, title_y, name, ha="center", va="center", fontsize=fs, fontweight="bold",
            style="italic" if abstract else "normal", color=NAVY, zorder=4)
    for i, m in enumerate(members):
        ax.text(x + 0.5, y_top - head - 0.85 - i * 1.35, m, ha="left", va="center", fontsize=fs - 1.3,
                family="DejaVu Sans Mono", zorder=4)
    return x, y, w, h


def generalize(ax, p, q, dashed=False):
    arrow(ax, p, q, dashed=dashed, style="-|>", ms=16, fc="white", lw=1.3)


def panel(ax, x, y, w, h, title, where):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=PALE, ec=GREY, lw=1.2, zorder=1))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="center", fontsize=12.5, fontweight="bold", color=NAVY, zorder=4)
    ax.text(x + w / 2, y + 1.3, where, ha="center", va="center", fontsize=9, color=GREY, style="italic", zorder=4)


def patterns():
    W, H = 104, 70
    fig, ax = canvas(W, H, 16)
    ax.text(W / 2, 67.6, "Design patterns — where each one lives", ha="center", va="center",
            fontsize=19, fontweight="bold", color=NAVY)
    pw, ph = 32.5, 31
    px = [2, 35.75, 69.5]
    top_y, bot_y = 34.2, 1.5

    # 1 API Gateway
    x0, y0 = px[0], top_y
    panel(ax, x0, y0, pw, ph, "1. API Gateway (architectural)", "in front of all five services")
    box(ax, x0 + 1.5, y0 + 18.5, 8, 5, "4 clients", fc=BEIGE, fs=9)
    box(ax, x0 + 13, y0 + 17.5, 8.5, 7, "API\nGateway", fc=NAVY, tc="white", fs=9.5, bold=True)
    arrow(ax, (x0 + 9.5, y0 + 21), (x0 + 13, y0 + 21))
    for i, s in enumerate(["Catalog", "Evidence", "Loans …"]):
        yy = y0 + 23.2 - i * 3.6
        box(ax, x0 + 24.3, yy - 1.3, 7.2, 2.6, s, fs=8)
        arrow(ax, (x0 + 21.5, y0 + 21), (x0 + 24.3, yy), lw=1.2, ms=10)
    label(ax, x0 + pw / 2, y0 + 9.8, "one place for login check, routing\nand rate limiting; services are\n"
          "never exposed directly", fs=8.5, color=GREY, bg=None)

    # 2 Database per service
    x0 = px[1]
    panel(ax, x0, y0, pw, ph, "2. Database per Service (arch.)", "five SQL Server databases, one per service")
    for j, (s, d) in enumerate([("Evidence\nservice", "claim DB"), ("Catalog\nservice", "object DB")]):
        bx = x0 + 3 + j * 17
        box(ax, bx, y0 + 20.5, 9.5, 5, s, fc=TEAL, tc="white", fs=9)
        box(ax, bx, y0 + 11.5, 9.5, 4.2, d, fc="white", ec=TEAL, fs=9)
        arrow(ax, (bx + 4.75, y0 + 20.5), (bx + 4.75, y0 + 15.7))
        label(ax, bx + 5.2, y0 + 18.1, "SQL", fs=7.5, ha="left", bg=None)
    arrow(ax, (x0 + 12.5, y0 + 23), (x0 + 20, y0 + 23))
    label(ax, x0 + 16.25, y0 + 25.2, "REST", fs=7.5, bg=None)
    ax.plot([x0 + 13.5, x0 + 19], [y0 + 13.6] * 2, color=RED, lw=2, ls=(0, (3, 2)), zorder=3)
    ax.text(x0 + 16.25, y0 + 13.6, "✕", color=RED, fontsize=13, ha="center", va="center", zorder=5,
            bbox=dict(fc=PALE, ec="none", pad=0.5))
    label(ax, x0 + pw / 2, y0 + 7, "no shared tables, no cross-database joins:\ntalk only through APIs and events",
          fs=8.5, color=GREY, bg=None)

    # 3 Publish-subscribe
    x0 = px[2]
    panel(ax, x0, y0, pw, ph, "3. Publish–Subscribe (arch.)", "broker topics between all services")
    box(ax, x0 + 1.5, y0 + 19, 8.5, 5, "Evidence\n(publisher)", fc=TEAL, tc="white", fs=8.5)
    box(ax, x0 + 13, y0 + 19, 7, 5, "Broker\ntopic", fc=PURPLE, tc="white", fs=8.5)
    arrow(ax, (x0 + 10, y0 + 21.5), (x0 + 13, y0 + 21.5), color=PURPLE, dashed=True)
    label(ax, x0 + 11.5, y0 + 25, "ClaimAdded", fs=7.5, color=PURPLE, bg=None)
    for i, s in enumerate(["Ownership", "Alerts", "Read model"]):
        yy = y0 + 25 - i * 3.5
        box(ax, x0 + 23.3, yy - 1.3, 8.2, 2.6, s, fs=8)
        arrow(ax, (x0 + 20, y0 + 21.5), (x0 + 23.3, yy), color=PURPLE, dashed=True, lw=1.2, ms=10)
    label(ax, x0 + pw / 2, y0 + 9.8, "the curator saving a claim does not wait;\nthe publisher does not know "
          "who listens", fs=8.5, color=GREY, bg=None)

    # 4 Composite (class diagram)
    x0, y0 = px[0], bot_y
    panel(ax, x0, y0, pw, ph, "4. Composite (object-oriented)", "Collection Catalog service · fragment trees, Q2")
    _, cy, cw, ch = uml(ax, x0 + 6, y0 + 27, 16, "MuseumObject",
                        ["objectId, title", "+parts(): list", "+holders(): set"], stereotype="«abstract»", abstract=True)
    # composite self-association: filled diamond on the whole side
    dx, dy = x0 + 22, y0 + 23.5
    ax.add_patch(Polygon([[dx, dy], [dx + 0.9, dy + 0.55], [dx + 1.8, dy], [dx + 0.9, dy - 0.55]], closed=True,
                         fc=NAVY, ec=NAVY, zorder=5))
    line(ax, [(dx + 1.8, dy), (x0 + 27.5, dy), (x0 + 27.5, y0 + 18.5), (x0 + 20, y0 + 18.5), (x0 + 20, cy)], lw=1.2)
    ax.text(x0 + 28, y0 + 21, "children\n0..*", fontsize=7.5, color=NAVY, va="center")
    ax.text(x0 + 20.5, y0 + 17.6, "parent 0..1", fontsize=7.5, color=NAVY, va="center")
    uml(ax, x0 + 1.5, y0 + 11.5, 12, "WholeObject", ["accessionNo"])
    uml(ax, x0 + 17.5, y0 + 11.5, 12, "Fragment", ["partLabel"])
    generalize(ax, (x0 + 7.5, y0 + 11.5), (x0 + 10, cy))
    generalize(ax, (x0 + 23.5, y0 + 11.5), (x0 + 15, cy))
    label(ax, x0 + pw / 2, y0 + 4.3, "a fragment can itself hold fragments (the vase rim chip)",
          fs=8, color=GREY, bg=None)

    # 5 Strategy (class diagram)
    x0 = px[1]
    panel(ax, x0, y0, pw, ph, "5. Strategy (object-oriented)", "Parties & Ownership service · gaps, Q1")
    _, gy, _, _ = uml(ax, x0 + 1.2, y0 + 27, 13.3, "GapAnalyzer", ["-strategy", "+findGaps(obj,", "  1933, 1945)"])
    _, sy, _, _ = uml(ax, x0 + 17.8, y0 + 27, 13.5, "GapStrategy", ["+gaps(periods,", "  from, to)"],
                      stereotype="«interface»", fc=BEIGE)
    arrow(ax, (x0 + 14.5, y0 + 24), (x0 + 17.8, y0 + 24), style="->", ms=12)
    label(ax, x0 + 16.15, y0 + 25.2, "uses", fs=7.5, bg=None)
    uml(ax, x0 + 2.5, y0 + 13.5, 12.5, "DefiniteGap\nStrategy", ["(Q1 today)"], fs=8)
    uml(ax, x0 + 17.5, y0 + 13.5, 12.5, "PossibleGap\nStrategy", ["(swap in later)"], fs=8)
    generalize(ax, (x0 + 8.75, y0 + 13.5), (x0 + 22, sy), dashed=True)
    generalize(ax, (x0 + 23.75, y0 + 13.5), (x0 + 25.5, sy), dashed=True)
    label(ax, x0 + pw / 2, y0 + 4.3, "two honest meanings of a gap; callers never change", fs=8, color=GREY, bg=None)

    # 6 State (class diagram)
    x0 = px[2]
    panel(ax, x0, y0, pw, ph, "6. State (object-oriented)", "Provenance Evidence service · claim review")
    _, ry, _, _ = uml(ax, x0 + 1.2, y0 + 27, 13.3, "ClaimReview", ["-state", "+accept()", "+contradict()"])
    _, sy, _, _ = uml(ax, x0 + 17.8, y0 + 27, 13.5, "ReviewState", ["+accept(r)", "+contradict(r)"],
                      stereotype="«interface»", fc=BEIGE)
    arrow(ax, (x0 + 14.5, y0 + 24), (x0 + 17.8, y0 + 24), style="->", ms=12)
    label(ax, x0 + 16.15, y0 + 25.6, "uses", fs=7.5, bg=None)
    names = ["Submitted", "Under\nReview", "Accepted\nAsEvidence", "Contra-\ndicting"]
    for i, n in enumerate(names):
        bx = x0 + 1.2 + i * 7.6
        ax.add_patch(Rectangle((bx, y0 + 8.5), 6.6, 4.4, fc=LIGHT, ec=NAVY, lw=1.3, zorder=2))
        ax.text(bx + 3.3, y0 + 10.7, n, ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY, zorder=4)
        generalize(ax, (bx + 3.3, y0 + 12.9), (x0 + 19 + i * 3.3, sy), dashed=True)
    label(ax, x0 + pw / 2, y0 + 5.3, "state changes, the claim is never deleted", fs=8, color=GREY, bg=None)
    save(fig, "patterns")
    plt.close(fig)


# ----------------------------------------------------------------------------- sequence
def sequence():
    W, H = 104, 90
    fig, ax = canvas(W, H, 16)
    ax.text(W / 2, 87.5, "Critical flow — add a new ownership claim from a source", ha="center", va="center",
            fontsize=19, fontweight="bold", color=NAVY)
    lanes = ["Curator\n(console)", "API Gateway\n+ Identity", "Provenance\nEvidence svc", "Evidence DB\n(SQL Server)",
             "Collection\nCatalog svc", "Parties &\nOwnership svc", "Message\nbroker", "Alerts +\nAudit log"]
    X = [6.5, 19.5, 33, 46, 59, 72, 85, 97.5]
    top, bottom = 78.5, 17.2
    for i, (x, n) in enumerate(zip(X, lanes)):
        fc, tc = (NAVY, "white") if i == 2 else ((PURPLE, "white") if i == 6 else (BEIGE, "black"))
        box(ax, x - 5.6, top, 11.2, 5.2, n, fc=fc, tc=tc, fs=9.5)
        ax.plot([x, x], [top, bottom], color=GREY, lw=1, ls=(0, (4, 3)), zorder=1)

    y = [75.0]

    def nxt(step=3.15):
        y[0] -= step
        return y[0]

    def msg(i, j, text, n, kind="sync", step=3.15, fail=None):
        yy = nxt(step)
        dashed = kind != "sync"
        color = PURPLE if kind == "async" else NAVY
        style = "-|>" if kind != "return" else "->"
        arrow(ax, (X[i], yy), (X[j], yy), color=color, dashed=dashed, style=style, lw=1.4)
        lx = min(X[i], X[j]) + 0.8
        label(ax, lx, yy + 1.05, f"{n}. {text}", fs=8.2, ha="left", color=color)
        if fail:
            mark(max(X[i], X[j]) + 0.8, yy, fail)

    def self_call(i, text, n, step=3.6):
        yy = nxt(step)
        line(ax, [(X[i], yy + 0.9), (X[i] + 2.4, yy + 0.9), (X[i] + 2.4, yy - 0.6)], lw=1.3)
        arrow(ax, (X[i] + 2.4, yy - 0.6), (X[i] + 0.25, yy - 0.6), lw=1.3, ms=10)
        label(ax, X[i] + 3.1, yy + 0.15, f"{n}. {text}", fs=8.2, ha="left")

    def mark(x, yy, letter):
        ax.text(x, yy, letter, fontsize=8, fontweight="bold", color="white", ha="left", va="center", zorder=7,
                bbox=dict(boxstyle="circle,pad=0.25", fc=ORANGE, ec="none"))

    msg(0, 1, "POST /claims  (object, source, owner, years, confidence, original wording)", 1)
    self_call(1, "verify OIDC token + curator role", 2)
    mark(X[1] - 3.2, y[0] + 0.15, "A")
    msg(1, 2, "forward request (REST)", 3)
    msg(2, 4, "GET /objects/{id} — exists? which holder?", 4, fail="B")
    msg(4, 2, "object summary", 5, kind="return")
    msg(2, 5, "GET owner + current ownership periods", 6, fail="B")
    msg(5, 2, "owner + periods", 7, kind="return")
    msg(2, 3, "SELECT overlapping claims (Q3 logic)", 8)
    msg(3, 2, "existing claims", 9, kind="return")
    self_call(2, "validate year ranges + confidence; propose stance", 10)
    msg(2, 3, "BEGIN TRAN: INSERT claim + period_evidence + outbox row; COMMIT", 11, step=3.6)
    msg(2, 1, "201 Created — claim id, proposed stance, contradictions found", 12, kind="return")
    msg(1, 0, "stored, not yet believed", 13, kind="return")
    msg(2, 6, "outbox relay publishes ClaimAdded (async)", 14, kind="async", step=4.2, fail="C")
    msg(6, 5, "ClaimAdded → re-evaluate period (may publish OwnershipPeriodRevised)", 15, kind="async")
    msg(6, 7, "alert senior curator + audit entry", 16, kind="async")
    msg(6, 2, "ack → outbox row marked sent", 17, kind="return")

    # what happens if a service is down
    box(ax, 2, 1.2, 100, 13.5, "", fc="#FDF3E7", ec=ORANGE, lw=1.6)
    ax.text(4, 12.6, "If a service is down", fontsize=11.5, fontweight="bold", color=ORANGE, va="center")
    rows = [("A", "Gateway or identity provider down → fail closed: nothing is accepted without a verified token."),
            ("B", "Catalog or Ownership down during steps 4–7 → clean 503 to the curator, no partial claim is saved; "
                  "the curator retries."),
            ("C", "Broker, Ownership or Alerts down after step 11 → the claim is already safely stored; the outbox "
                  "re-publishes ClaimAdded until step 17's ack,\n     and consumers ignore duplicates using the claim id "
                  "as idempotency key, so evidence is never counted twice.")]
    yy = 10
    for letter, text in rows:
        mark(4, yy, letter)
        ax.text(6.3, yy, text, fontsize=9, va="center", color="black", linespacing=1.3)
        yy -= 2.6 if letter != "B" else 3.3
    save(fig, "sequence")
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    patterns()
    sequence()
    print("wrote architecture.png, patterns.png, sequence.png in", OUT)
