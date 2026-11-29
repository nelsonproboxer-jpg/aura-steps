"""A-03  Comprehensive site plan 1:100."""
from shapely.geometry import box
import model as M
import geom as G
import geom_site as GS
from cad import (Sheet, View, scale_bar, view_title, north_arrow, legend_item, INK, GREY, LGREY,
                 POCHE, PAVE, PAVE_D, GRASS_D, TREE, TREE_D, WATER, WIND, ACCENT, white, rgb)

INFO = dict(number="A-03", title="COMPREHENSIVE SITE PLAN",
            subtitle="Ground-floor plan of all buildings with site works, landscape and services.",
            scale="1:100")


def build(path):
    s = Sheet(path, INFO)
    s.frame()
    v = View(s, 100, ox=25.5, oy=28.5, mx0=0, my0=0)
    # verge strip (part of road reserve) below the boundary
    v.rect(-0.6, -1.65, M.SITE_W + 0.6, 0, None, fill=rgb("#eef0ea"))
    v.line(-0.6, -1.65, M.SITE_W + 0.6, -1.65, "f", GREY, dash=[3, 1])
    v.text(M.SITE_W - 0.3, -1.35, "ROAD VERGE + DRAIN  →  ACCESS ROAD", 1.5, "Sans-B", anchor="r",
           color=GREY)
    GS.draw_site_plan(v)
    GS.spot_levels(v)

    # unit labels
    for u in range(1, M.N_UNITS + 1):
        x, y = M.to_global(u, 2.1, -0.45)
        v.text(x, y, f"STUDIO {u}", 1.9, "Sans-B", anchor="c")
        v.text(x, y - 0.40, "accessible" if u == M.ACCESSIBLE_UNIT else
               ("standard" if u % 2 else "mirrored"), 1.4, anchor="c", color=GREY)
    v.text((M.BAR_X0 + M.BAR_X1) / 2, M.GRID_Y["A"] + 0.55, "SHARED VERANDA / WALKWAY (2400) — shaded",
           1.6, "Sans-B", anchor="c")
    v.text(13.0, M.BAR_Y1 + 0.28, "rear apron + drain", 1.3, anchor="c", color=GREY)
    v.text(9.0, 11.85, "COURTYARD", 2.4, "Sans-B", anchor="c")
    v.text(M.PERGOLA[0] + M.PERGOLA[2] / 2, M.PERGOLA[1] - 0.62, "PERGOLA + SEATING", 1.4,
           "Sans-B", anchor="c")
    v.text(21.0, 5.0, "PARKING AISLE", 1.5, "Sans-B", anchor="c", rot=90)
    v.text(21.6, 5.0, "interlocking pavers", 1.2, anchor="c", color=GREY, rot=90)
    v.text(26.6, 10.05 - 2.4, "grass pavers", 1.2, anchor="c", color=GREY)
    v.text(16.6, 7.15, "FORECOURT", 1.5, "Sans-B", anchor="c")
    v.text(16.6, 6.75, "fire assembly point", 1.2, anchor="c", color=ACCENT)
    v.text(1.6, 6.6, "drying", 1.2, anchor="c", color=GREY)
    v.text(1.6, 6.25, "yard", 1.2, anchor="c", color=GREY)

    # key dimensions (setbacks)
    # (dimensioned to the structural grid so every figure is a whole millimetre)
    v.dim_chain([0, M.GRID_X[0], M.GRID_X[-1], M.SITE_W], 24.45, "x", size=1.6)
    v.dim_chain([M.GRID_Y["C"], M.SITE_D], 4.6, "y", size=1.6)
    v.dim_chain([0, M.PAV_GY[0]], 5.6, "y", size=1.6)
    v.dim_chain([0, M.GRID_Y["A"], M.GRID_Y["B"], M.GRID_Y["C"]], 29.45, "y", size=1.6, side=-1)
    for x, lab in ((M.GRID_X[0], "1"), (M.GRID_X[-1], "7")):
        v.grid_line(x, 23.0, x, 24.2)
    v.text(M.GRID_X[0], 23.0 - 0.35, "grid 1", 1.2, anchor="c", color=GREY)
    v.text(M.GRID_X[-1], 23.0 - 0.35, "grid 7", 1.2, anchor="c", color=GREY)
    # section markers
    v.section_mark(M.SEC_A_X, M.SITE_D + 0.15, M.SEC_A_X, -1.0, "A", "A-07", look=-1, size=2.4)
    v.section_mark(M.SITE_W + 0.35, M.SEC_B_Y, -0.35, M.SEC_B_Y, "B", "A-07", look=-1, size=2.4)

    view_title(s, 27, 20.0, "SITE PLAN", None, num=1, size=3.0)
    s.text(27 + 9.5, 15.4, "SCALE 1:100", 1.9)
    scale_bar(s, 70, 15.6, 100, 5, 1, label=False)

    # ---------------- legend + data in title strip
    x = s.notes_x0
    y = s.notes_top - 4.2
    s.text(x, y, "LEGEND", 1.7, "Sans-B", color=GREY)
    y -= 3.6
    sw = [
        ("box", POCHE, "Boundary wall 2.1 m (W, N, E)"),
        ("hatch", None, "Front wall 0.9 m + railing"),
        ("box", rgb("#2b2b2b"), "Walls cut at 1.2 m (225 / 150 block)"),
        ("box", INK, "RC columns 225 x 225"),
        ("dash", None, "Roof overhang above"),
        ("box", PAVE, "Concrete paving slabs 600 x 300"),
        ("box", GS.ASPH, "Interlocking pavers (aisle)"),
        ("box", GS.GRASSPAVE, "Grass pavers (bays, permeable)"),
        ("box", GS.LAWN, "Lawn"),
        ("box", GS.PLANT, "Hedge / shrub planting"),
        ("tree", None, "Shade tree (canopy)"),
        ("lvl", None, "Spot level (m)"),
        ("sw", WIND, "Surface-water drain"),
        ("fd", ACCENT, "Foul drain + inspection chamber"),
        ("circ", WATER, "RWT tank / SA soakaway"),
    ]
    for kind, col, lab in sw:
        X = x
        if kind == "box":
            s.rect(X, y - 0.5, 7, 2.5, pen="f", fill=col)
        elif kind == "hatch":
            s.rect(X, y - 0.5, 7, 2.5, pen="f", fill=white)
            for k in range(12):
                s.line(X + 0.3 + k * 0.58, y - 0.5, X + 0.3 + k * 0.58, y + 2.0, "hair")
        elif kind == "dash":
            s.line(X, y + 0.7, X + 7, y + 0.7, "f", dash=[2.2, 1.0])
        elif kind == "tree":
            s.c.setFillColor(TREE); s.pen("f", TREE_D); s.c.circle(X + 3.5, y + 0.7, 1.6, stroke=1, fill=1)
        elif kind == "lvl":
            s.c.setFillColor(white); s.pen("f"); s.c.circle(X + 3.5, y + 0.7, 1.2, stroke=1, fill=1)
        elif kind == "sw":
            s.line(X, y + 0.7, X + 7, y + 0.7, 0.35, col, dash=[1.4, 0.6])
        elif kind == "fd":
            s.line(X, y + 0.7, X + 7, y + 0.7, 0.35, col, dash=[2.4, 0.6, 0.5, 0.6])
            s.rect(X + 2.8, y - 0.1, 1.6, 1.6, pen="f", fill=white, color=col)
        elif kind == "circ":
            s.c.setFillColor(col); s.pen("f", WIND); s.c.circle(X + 3.5, y + 0.7, 1.2, stroke=1, fill=1)
        s.text(X + 9, y, lab, 1.65)
        y -= 3.15
    y -= 1.5
    s.text(x, y, "SITE DATA", 1.7, "Sans-B", color=GREY)
    y -= 3.4
    a = M.areas()
    hard = GS.hard_areas().intersection(box(0, 0, M.SITE_W, M.SITE_D)).area
    soft = M.SITE_AREA - hard
    grass_pave = G.footprints()["bays"].area
    land = M.SITE_AREA - a['built']
    rows = [("Site area", f"{M.SITE_AREA:.0f} m²"),
            ("Coverage: buildings + shared", f"{a['built']:.0f} m²  ({a['coverage']*100:.1f}%)"),
            ("Landscape (open space)", f"{land:.0f} m²  ({land / M.SITE_AREA * 100:.1f}%)"),
            ("  of which lawn + planting", f"{soft:.0f} m²  ({soft / M.SITE_AREA * 100:.1f}%)"),
            ("  of which grass pavers", f"{grass_pave:.0f} m²  ({grass_pave / M.SITE_AREA * 100:.1f}%)"),
            ("Studio units", "6 (1 accessible)"),
            ("Parking", "2 + 1 accessible; 6 bicycles")]
    for n, val in rows:
        s.text(x, y, n, 1.7)
        s.text(x + s.notes_w, y, val, 1.7, "Sans-B", anchor="r")
        s.line(x, y - 0.9, x + s.notes_w, y - 0.9, "hair", LGREY)
        y -= 3.0
    y -= 1.6
    y = s.para(x, y, "Road on the south and all levels are studio assumptions; datum ±0.000 = "
               "finished courtyard. Building setbacks: 2.29 m W/E, 2.39 m N.", 1.6, s.notes_w,
               color=GREY)
    north_arrow(s, x + s.notes_w - 6, s.notes_bottom + 8, 4.5)
    s.save()


if __name__ == "__main__":
    build("out/A-03_site_plan.pdf")
