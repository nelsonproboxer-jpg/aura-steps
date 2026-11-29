"""M-01 site base template + M-02.. cut sheets for the 1:100 physical model.

All pieces are true size at 1:100 (1 m = 10 mm).  Roof planes are given as
TRUE SHAPES (slope lengths), not plan lengths.
"""
import math
from shapely.geometry import box
import model as M
import geom as G
import geom_site as GS
from cad import (Sheet, View, INK, GREY, LGREY, ACCENT, WIND, TREE, TREE_D, white, rgb,
                 north_arrow, scale_bar)

K = 10.0                      # mm per metre at 1:100
CUT = ACCENT                  # cut lines
GLUE = rgb("#e9e4da")
T = M.TAN
COS = math.cos(math.radians(M.PITCH))
WALL_H = M.LV_WALLPLATE - M.LV_FFL          # 3.15 m
PAV_WALL_H = 3.15


# ============================================================ M-01 BASE =====
def m01(path):
    s = Sheet(path, dict(number="M-01", title="PHYSICAL MODEL 1:100 — SITE BASE TEMPLATE",
                         subtitle="Print at 100%, glue to a 3 mm greyboard base, then fix the "
                                  "pieces from the cut sheets on the marked positions.",
                         scale="1:100"))
    s.frame()
    v = View(s, 100, ox=25.5, oy=33.6, mx0=0, my0=0)
    W, D = M.SITE_W, M.SITE_D
    # board outline incl. 2 m verge strip
    v.rect(-0.0, -M.VERGE, W, D, 0.5, color=CUT)
    v.text(W / 2, -M.VERGE + 0.55, "ROAD VERGE (paint grey)", 1.6, "Sans-B", anchor="c", color=GREY)
    v.line(0, 0, W, 0, "f", dash=[1.2, 0.8])
    fp = G.footprints()
    pav, steps, aprons = GS.paving()
    v.shape(pav, "hair", fill=rgb("#f4f1ea"))
    v.shape(fp["aisle"], "hair", fill=rgb("#ecebe8"))
    v.shape(fp["bays"], "hair", fill=rgb("#eef3e6"))
    # glue positions (buildings, walls, structures)
    glue = [("bar", "RESIDENTIAL PLINTH  (M-02: P1 + P2)"), ("veranda", ""), ("pavilion", "PAVILION (M-04)"),
            ("canopy", ""), ("security", "SECURITY"), ("bikes", "BIKES"), ("refuse", "REFUSE"),
            ("ramp", "RAMP")]
    for k, lab in glue:
        v.shape(fp[k], "t", fill=GLUE)
    v.rect(M.BAR_X0, M.PLINTH_Y0, M.BAR_X1, M.BAR_Y1, "t", fill=GLUE)
    v.text((M.BAR_X0 + M.BAR_X1) / 2, (M.PLINTH_Y0 + M.BAR_Y1) / 2, "RESIDENTIAL PLINTH — glue P1 + P2 (M-02) here",
           2.4, "Sans-B", anchor="c")
    v.text((M.PAV_X0 + M.PAV_X1) / 2, 4.3, "PAVILION — glue PV-PLINTH (M-04)", 2.0, "Sans-B", anchor="c")
    v.text((M.SEC[0] + M.SEC[2]) / 2, 1.8, "SEC", 1.6, "Sans-B", anchor="c")
    for x0, x1 in M.STEPS:
        v.rect(x0, M.PLINTH_Y0 - M.STEP_PROJ, x1, M.PLINTH_Y0, "t", fill=GLUE)
    # boundary wall strips
    t = M.BWALL_T
    for (a, b, c, d) in ((0, 0, t, D), (0, D - t, W, D), (W - t, 0, W, D)):
        v.rect(a, b, c, d, "f", fill=rgb("#bdbdbd"))
    full, front = GS.boundary()
    v.shape(front, "f", fill=rgb("#dcdcdc"))
    # pergola posts + trees (drill points)
    px, py, pw, pd = M.PERGOLA
    for (x, y) in ((px, py), (px + pw, py), (px, py + pd), (px + pw, py + pd)):
        v.circle(x, y, 0.12, "f", fill=INK)
    v.text(px + pw / 2, py + pd / 2, "PERGOLA (4 posts, 1.5 mm dowel, 27 mm)", 1.4, anchor="c", color=GREY)
    for k, (x, y, r) in enumerate(M.TREES):
        v.circle(x, y, r, "f", color=TREE_D, dash=[1.0, 0.6])
        v.circle(x, y, 0.10, None, fill=INK)
        v.text(x + 0.25, y - 0.55, f"T{k + 1}", 1.4, "Sans-B", color=TREE_D)
    v.circle(*M.TANK[:2], M.TANK[2], "f", color=WIND)
    v.text(M.TANK[0], M.TANK[1] - 0.2, "RWT", 1.3, anchor="c", color=WIND)
    # gates
    for g0, g1, lab in ((*M.PED_GATE, "ped. gate"), (*M.VEH_GATE, "vehicle gate")):
        v.text((g0 + g1) / 2, -0.75, lab, 1.4, anchor="c", color=GREY)
    # dims of board
    v.dim_chain([0, W], D - 0.9, "x", size=1.8)
    v.dim_chain([-M.VERGE, 0, D], -0.6, "y", size=1.8)
    # legend
    x = s.notes_x0
    y = s.notes_top - 4.2
    s.text(x, y, "LEGEND", 1.7, "Sans-B", color=GREY)
    y -= 4.0
    for kind, lab in (("cut", "Cut line (board edge)"), ("glue", "Glue position for a piece"),
                      ("wall", "Boundary wall strip (M-04)"), ("dash", "Tree canopy outline"),
                      ("dot", "Drill Ø2: tree trunk / pergola post")):
        if kind == "cut":
            s.line(x, y + 0.7, x + 7, y + 0.7, 0.5, CUT)
        elif kind == "glue":
            s.rect(x, y - 0.5, 7, 2.5, pen="t", fill=GLUE)
        elif kind == "wall":
            s.rect(x, y - 0.2, 7, 1.8, pen="f", fill=rgb("#bdbdbd"))
        elif kind == "dash":
            s.line(x, y + 0.7, x + 7, y + 0.7, "f", TREE_D, dash=[1.0, 0.6])
        else:
            s.c.setFillColor(INK); s.c.circle(x + 3.5, y + 0.7, 0.8, stroke=0, fill=1)
        s.text(x + 9, y, lab, 1.75)
        y -= 3.6
    y -= 2
    s.text(x, y, "MATERIALS", 1.7, "Sans-B", color=GREY)
    y -= 3.6
    for t in ("Base: 3 mm greyboard, 300 x 270 mm.",
              "Walls: 2 mm white mount board (= 200 mm real; walls are 225).",
              "Plinths: 3 mm + 1.5 mm board (= 450 mm FFL).",
              "Roofs: 1 mm card, painted terracotta.",
              "Columns: 2 mm square basswood.",
              "Trees: twisted wire + sponge; heights on M-04.",
              "Lawn: flocked paper or green card; paths: light grey card."):
        y = s.para(x, y, "– " + t, 1.65, s.notes_w) - 0.6
    north_arrow(s, x + s.notes_w - 6, s.notes_bottom + 8, 4.5)
    s.save()


# ======================================================== PIECES ============
def wall_piece(name, length, height, holes, note, qty=1, mirror=False):
    """holes: (a0, a1, z0, z1) in metres along the wall from its left end."""
    if mirror:
        holes = [(length - a1, length - a0, z0, z1) for (a0, a1, z0, z1) in holes]
    return dict(name=name, w=length * K, h=height * K, kind="rect",
                holes=[(a0 * K, z0 * K, a1 * K, z1 * K) for (a0, a1, z0, z1) in holes],
                note=note, qty=qty)


def roof_pieces(prefix, x0, y0, x1, y1, note):
    half = (y1 - y0) / 2
    slope = half / COS
    L = x1 - x0
    ridge = max(L - 2 * half, 0.0)
    out = [dict(name=f"{prefix}-S", w=L * K, h=slope * K, kind="trap", top=ridge * K,
                note=f"{note}: south plane, true shape", qty=1),
           dict(name=f"{prefix}-N", w=L * K, h=slope * K, kind="trap", top=ridge * K,
                note=f"{note}: north plane, true shape", qty=1),
           dict(name=f"{prefix}-E/W", w=(y1 - y0) * K, h=slope * K, kind="trap", top=0.0,
                note=f"{note}: hip ends, cut 2", qty=2)]
    return out


def block_pieces():
    P = []
    L = M.BAR_X1 - M.BAR_X0
    fr, rr = [], []
    for i in range(1, M.N_UNITS + 1):
        for op in M.unit_openings(i):
            g = G.opening_box(i, op)
            a0, a1 = g.bounds[0] - M.BAR_X0, g.bounds[2] - M.BAR_X0
            z1 = op.head + (0.30 if op.kind == "door" else 0)
            if op.wall == "front":
                fr.append((a0, a1, op.sill, z1))
            elif op.wall == "rear":
                rr.append((a0, a1, op.sill, z1))
    P.append(wall_piece("W-S", L, WALL_H, fr, "Block front (south) wall, seen from outside"))
    P.append(wall_piece("W-N", L, WALL_H, rr, "Block rear (north) wall, seen from outside", mirror=True))
    inner = (M.BAR_Y1 - M.BAR_Y0) - 2 * M.T_EXT
    P.append(wall_piece("W-E/W", inner, WALL_H, [], "End walls (blank), cut 2", qty=2))
    P.append(wall_piece("W-P", inner, WALL_H, [], "Party walls, cut 5", qty=5))
    P.append(dict(name="P1/P2", w=L * K, h=(M.BAR_Y1 - M.PLINTH_Y0) * K, kind="rect", holes=[],
                  note="Block plinth: cut P1 in 3 mm + P2 in 1.5 mm board", qty=2))
    P.append(dict(name="BEAM", w=L * K, h=M.COL * K, kind="rect", holes=[],
                  note="Veranda beam (sits on 7 columns, 29.3 mm tall)", qty=1))
    return P


def roof_block():
    x0, y0, x1, y1 = M.roof_bar()
    return roof_pieces("R", x0, y0, x1, y1, "Block roof")


def other_pieces():
    P = []
    # pavilion walls
    L = M.PAV_X1 - M.PAV_X0
    n, s_ = [], []
    for o in M.PAV_OPENINGS:
        ax, line, a0, a1, sill, head, kind, lab = o
        if ax == "y" and line == M.PAV_GY[1]:
            n.append((a0 - M.PAV_X0, a1 - M.PAV_X0, sill, head))
        elif ax == "y" and line == M.PAV_GY[0]:
            s_.append((a0 - M.PAV_X0, a1 - M.PAV_X0, sill, head))
    P.append(wall_piece("PV-N", L, PAV_WALL_H, n, "Pavilion north wall, from outside", mirror=True))
    P.append(wall_piece("PV-S", L, PAV_WALL_H, s_, "Pavilion south wall, from outside"))
    inner = (M.PAV_Y1 - M.PAV_Y0) - 2 * M.T_EXT
    eh = []
    for o in M.PAV_OPENINGS:
        ax, line, a0, a1, sill, head, kind, lab = o
        if ax == "x":
            eh.append((a0 - (M.PAV_Y0 + M.T_EXT), a1 - (M.PAV_Y0 + M.T_EXT), sill, head))
    P.append(wall_piece("PV-E", inner, PAV_WALL_H, eh, "Pavilion east wall, from outside"))
    P.append(wall_piece("PV-W", inner, PAV_WALL_H, [], "Pavilion west wall (blank)"))
    P.append(dict(name="PV-PL", w=L * K, h=(M.PAV_GY[2] + M.COL / 2 - M.PAV_Y0) * K, kind="rect",
                  holes=[], note="Pavilion plinth incl. canopy, 1.5 mm board", qty=1))
    P += roof_pieces("PR", *M.roof_pav(), "Pavilion roof")
    # security
    sx0, sy0, sx1, sy1 = M.SEC
    P.append(wall_piece("SEC", sx1 - sx0, 2.6, [(0.6, 1.8, 0.9, 2.1)], "Security walls, cut 4 "
                        "(window opening on each)", qty=4))
    e = 0.45
    P += [dict(name="SR", w=(sx1 - sx0 + 2 * e) * K, h=((sx1 - sx0) / 2 + e) / COS * K, kind="trap",
               top=0.0, note="Security roof (pyramid), cut 4", qty=4)]
    # boundary walls
    W, D = M.SITE_W, M.SITE_D
    P.append(wall_piece("BW-N", W, M.BWALL_H, [], "Rear boundary wall"))
    P.append(wall_piece("BW-E/W", D, M.BWALL_H, [], "Side boundary walls, cut 2", qty=2))
    P.append(wall_piece("BW-F1", M.PED_GATE[0], M.FRONT_H, [], "Front wall west of ped. gate"))
    P.append(wall_piece("BW-F2", M.VEH_GATE[0] - M.PED_GATE[1], M.FRONT_H, [], "Front wall between gates"))
    P.append(wall_piece("BW-F3", W - M.VEH_GATE[1], M.FRONT_H, [], "Front wall east of vehicle gate"))
    return P


def draw_piece(s, p, X, Y):
    w, h = p["w"], p["h"]
    c = s.c
    s.pen(0.4, CUT)
    if p["kind"] == "rect":
        c.setFillColor(white)
        c.rect(X, Y, w, h, stroke=1, fill=1)
        for (a0, z0, a1, z1) in p["holes"]:
            c.setFillColor(rgb("#f6e3dc"))
            c.rect(X + a0, Y + z0, a1 - a0, z1 - z0, stroke=1, fill=1)
    else:
        top = p["top"]
        pts = [(X, Y), (X + w, Y), (X + (w + top) / 2, Y + h), (X + (w - top) / 2, Y + h)]
        if top == 0:
            pts = pts[:3]
        pth = c.beginPath(); pth.moveTo(*pts[0])
        for q in pts[1:]:
            pth.lineTo(*q)
        pth.close(); c.setFillColor(rgb("#f3e1d8")); c.drawPath(pth, stroke=1, fill=1)
        s.line(X + 1.5, Y + 0.8, X + w - 1.5, Y + 0.8, "hair", GREY, dash=[0.8, 0.6])
        s.text(X + w / 2, Y + 1.6, "eave", 1.2, anchor="c", color=GREY)
    q = f" x{p['qty']}" if p["qty"] > 1 else ""
    lab = f"{p['name']}{q}"
    tx, ty = (X + 1.2, Y + h - 2.6) if p["kind"] == "rect" else (X + w / 2, Y + h * 0.42)
    s.text(tx, ty, lab, 2.0, "Sans-B", anchor="l" if p["kind"] == "rect" else "c")
    s.text(X, Y - 2.4, f"{p['note']} — {w:.1f} x {h:.1f} mm", 1.45, color=GREY)


def pack(pieces, width=312.0, height=268.0, gap=6.0):
    """Shelf packing; returns list of pages, each a list of (piece, x, y)."""
    pages, page = [], []
    y = height
    x = 0.0
    shelf_h = 0.0
    for p in sorted(pieces, key=lambda p: -p["h"]):
        w, h = p["w"], p["h"]
        if x + w > width:
            y -= shelf_h + gap + 3
            x, shelf_h = 0.0, 0.0
        if y - h < 0:
            pages.append(page); page = []
            y, x, shelf_h = height, 0.0, 0.0
        page.append((p, x, y - h))
        x += w + gap
        shelf_h = max(shelf_h, h)
    if page:
        pages.append(page)
    return pages


def cut_sheets(start=2):
    groups = [("RESIDENTIAL BLOCK — WALLS + PLINTH", block_pieces()),
              ("RESIDENTIAL BLOCK — ROOF (TRUE SHAPES)", roof_block()),
              ("PAVILION, GATEHOUSE + BOUNDARY WALLS", other_pieces())]
    out = []
    n = start
    for title, pieces in groups:
        for k, page in enumerate(pack(pieces)):
            out.append((f"M-{n:02d}", title + (f" ({k + 1})" if k else ""), page))
            n += 1
    return out


def draw_cut_sheet(path, number, title, page):
    s = Sheet(path, dict(number=number, title=f"MODEL 1:100 — {title}",
                         subtitle="Cut on the red lines; shaded areas are openings to cut out. "
                                  "All pieces true size.", scale="1:100"))
    s.frame()
    for p, x, y in page:
        draw_piece(s, p, 20 + x, 14 + y)
    y = s.notes_top - 4.2
    s.text(s.notes_x0, y, "ASSEMBLY", 1.7, "Sans-B", color=GREY)
    y -= 3.6
    for t in ("Wall heights: block 31.5 mm (FFL to wall plate), pavilion 31.5 mm, security 26 mm, "
              "boundary 21 mm, front wall 9 mm.",
              "Glue long walls first, then end and party walls between them; check corners square.",
              "Roof planes are true shapes: S and N trapezoids meet the two hip triangles along "
              "the hips; ridge and hips meet at 25° slopes.",
              "Columns: 7 pieces of 2 mm basswood, 29.3 mm long, under the veranda beam.",
              "Openings follow the door/window schedule on A-04 (sills and heads exact)."):
        y = s.para(s.notes_x0, y, "– " + t, 1.65, s.notes_w) - 0.8
    s.save()


if __name__ == "__main__":
    m01("out/M-01_model_base.pdf")
    for num, title, page in cut_sheets():
        draw_cut_sheet(f"out/{num}_model_cut.pdf", num, title, page)
        print(num, title, len(page))
