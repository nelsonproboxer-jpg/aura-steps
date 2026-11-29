"""
Geometry builder: turns model.py numbers into shapely geometry in GLOBAL
site coordinates.  Plans at every scale draw from these same shapes.
"""
import math
from shapely.geometry import box, Polygon, Point, LineString
from shapely.ops import unary_union
import model as M
from cad import (View, INK, GREY, LGREY, POCHE, POCHE50, PAVE, PAVE_D, GRASS,
                 GRASS_D, WATER, white, rgb)

h = M.T_EXT / 2


def ubox(i, u0, v0, u1, v1):
    """Local unit rectangle -> global shapely box (handles mirroring)."""
    x0, y0 = M.to_global(i, u0, v0)
    x1, y1 = M.to_global(i, u1, v1)
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def opening_box(i, op):
    """Opening as a box through its wall."""
    if op.wall == "front":
        return ubox(i, op.u0, -h - 0.01, op.u1, h + 0.01)
    if op.wall == "rear":
        return ubox(i, op.u0, M.UNIT_D - h - 0.01, op.u1, M.UNIT_D + h + 0.01)
    if op.wall == "bathS":
        pv = M.unit_spec(i).part_v
        return ubox(i, op.u0, pv[0] - 0.01, op.u1, pv[1] + 0.01)
    raise ValueError(op.wall)


def cut_openings(i):
    """Openings that are cut by the plan plane (sill below 1.2 m)."""
    return [op for op in M.unit_openings(i) if op.sill < 1.2]


def bar_walls():
    gx, B, C = M.GRID_X, M.GRID_Y["B"], M.GRID_Y["C"]
    ext = [box(M.BAR_X0, B - h, M.BAR_X1, B + h), box(M.BAR_X0, C - h, M.BAR_X1, C + h)]
    for x in gx:
        ext.append(box(x - h, B - h, x + h, C + h))
    ext = unary_union(ext)
    part = []
    for i in range(1, M.N_UNITS + 1):
        pv = M.unit_spec(i).part_v
        part.append(ubox(i, M.PART_U[0], pv[0], M.PART_U[1], M.IB))
        part.append(ubox(i, M.PART_U[0], pv[0], M.IR, pv[1]))
    part = unary_union(part)
    holes_e, holes_p = [], []
    for i in range(1, M.N_UNITS + 1):
        for op in cut_openings(i):
            b = opening_box(i, op)
            (holes_p if op.wall == "bathS" else holes_e).append(b)
    ext = ext.difference(unary_union(holes_e))
    part = part.difference(unary_union(holes_p)).difference(ext)
    return ext, part


def bar_columns():
    cols = []
    for x in M.GRID_X:
        for y in (M.GRID_Y["A"], M.GRID_Y["B"], M.GRID_Y["C"]):
            cols.append(box(x - M.COL / 2, y - M.COL / 2, x + M.COL / 2, y + M.COL / 2))
    return cols


def veranda_slab():
    return box(M.BAR_X0, M.PLINTH_Y0, M.BAR_X1, M.BAR_Y0)


def screens():
    """Perforated block privacy screens between unit thresholds (150 thk, 900 long)."""
    out = []
    for x in M.GRID_X[1:-1]:
        out.append(box(x - 0.075, M.BAR_Y0 - 0.900, x + 0.075, M.BAR_Y0))
    return out


# ================================================================ PAINT ====
def draw_window(v, i, op, scale):
    """Plan window symbol in the wall gap."""
    b = opening_box(i, op)
    x0, y0, x1, y1 = b.bounds
    y0 += 0.01; y1 -= 0.01
    # frame lines at wall faces
    v.line(x0, y0, x1, y0, "f"); v.line(x0, y1, x1, y1, "f")
    v.line(x0, y0, x0, y1, "t"); v.line(x1, y0, x1, y1, "t")
    ym = (y0 + y1) / 2
    gap = 0.012 if scale <= 50 else 0.02
    v.line(x0, ym - gap, x1, ym - gap, "t")
    v.line(x0, ym + gap, x1, ym + gap, "t")
    # external sill (projects 50 beyond outer face)
    out = -1 if op.wall == "front" else 1
    yo = y0 if out < 0 else y1
    v.rect(x0 - 0.05, min(yo, yo + out * 0.05), x1 + 0.05, max(yo, yo + out * 0.05), "f")


def draw_high_window(v, i, op):
    b = opening_box(i, op)
    x0, y0, x1, y1 = b.bounds
    v.rect(x0, y0 + 0.01, x1, y1 - 0.01, "f", dash=[1.2, 0.8])


def draw_door(v, i, op, scale):
    """Hinged door at 90 deg open + swing arc (inward)."""
    x0, _, x1, _ = opening_box(i, op).bounds
    hinge = op.hinge
    _, m = M.unit_origin(i)[0], M.unit_origin(i)[2]
    if m:
        hinge = "L" if hinge == "R" else "R"
    yface = M.GRID_Y["B"] + h          # inner face of front wall
    w = x1 - x0
    t = 0.040
    if hinge == "R":
        hx = x1
        v.rect(hx - t, yface, hx, yface + w, "t", fill=white)
        v.arc(hx, yface, w, 90, 180, "f")
    else:
        hx = x0
        v.rect(hx, yface, hx + t, yface + w, "t", fill=white)
        v.arc(hx, yface, w, 0, 90, "f")
    # threshold line
    v.line(x0, M.GRID_Y["B"] - h, x1, M.GRID_Y["B"] - h, "f")


def draw_slider(v, i, op):
    x0, _, x1, _ = opening_box(i, op).bounds
    m = M.unit_origin(i)[2]
    y = M.GRID_Y["B"] + M.unit_spec(i).part_v[0] - 0.035
    w = x1 - x0
    # panel parked over the solid partition, towards the bath partition corner
    if not m:
        px0, px1 = x0 - w + 0.05, x0 + 0.05
    else:
        px0, px1 = x1 - 0.05, x1 + w - 0.05
    v.rect(px0, y - 0.03, px1, y + 0.0, "t", fill=white)
    # track + arrow
    v.line(min(px0, x0), y + 0.005, max(px1, x1), y + 0.005, "hair", GREY)
    ay = y - 0.12
    a0, a1 = (x0 + 0.15, x1 - 0.15) if not m else (x1 - 0.15, x0 + 0.15)
    v.line(a1, ay, a0, ay, "hair")
    d = 0.06 if a0 < a1 else -0.06
    v.pline([(a0 + d, ay + 0.04), (a0, ay), (a0 + d, ay - 0.04)], "hair")


# --------------------------------------------------------------- FURNITURE
def furn(v, i, detail=True):
    """Furniture + sanitary for unit i drawn in global coords."""
    F = "f" if detail else "xf"
    m = M.unit_origin(i)[2]

    def R(u0, v0, u1, v1, w=F, fill=None, dash=None):
        b = ubox(i, u0, v0, u1, v1)
        v.shape(b, w, fill=fill, dash=dash)
        return b

    def Ln(u0, v0, u1, v1, w="xf", dash=None, color=INK):
        a = M.to_global(i, u0, v0); b = M.to_global(i, u1, v1)
        v.line(a[0], a[1], b[0], b[1], w, color, dash)

    def C(u, vv, r, w="xf", fill=None):
        x, y = M.to_global(i, u, vv)
        v.circle(x, y, r, w, fill=fill)

    def T(u, vv, s, size=1.5, color=GREY):
        x, y = M.to_global(i, u, vv)
        v.text(x, y, s, size, anchor="c", color=color)

    sp = M.unit_spec(i)
    furniture = []
    for (u0, v0, u1, v1, kind, lab) in M.UNIT_FURN:
        if kind == "bed":
            u1 = u0 + sp.bed_w
        elif kind == "nightstand":
            u0 = M.IL + sp.bed_w + 0.05
            u1 = u0 + 0.40
        furniture.append((u0, v0, u1, v1, kind, lab))
    for (u0, v0, u1, v1, kind, lab) in furniture:
        if kind == "bed":
            R(u0, v0, u1, v1, F, fill=white)
            # pillows at head (rear wall)
            R(u0 + 0.08, v1 - 0.42, u0 + 0.64, v1 - 0.08, "xf")
            R(u1 - 0.64, v1 - 0.42, u1 - 0.08, v1 - 0.08, "xf")
            # duvet fold
            Ln(u0, v1 - 0.62, u1, v1 - 0.62, "xf")
            Ln(u0, v1 - 0.62, u1 - 0.35, v0, "hair")
            if detail:
                T((u0 + u1) / 2 - 0.18, v0 + 0.95, "BED", 1.5)
                T((u0 + u1) / 2 - 0.18, v0 + 0.72, f"{round((u1-u0)*1000)}x1950", 1.2)
        elif kind == "nightstand":
            R(u0, v0, u1, v1, F, fill=white)
            C((u0 + u1) / 2, (v0 + v1) / 2, 0.1, "hair")
        elif kind == "wardrobe":
            R(u0, v0, u1, v1, F, fill=white)
            Ln(u0 + 0.05, (v0 + v1) / 2, u1 - 0.05, (v0 + v1) / 2, "xf", dash=[1.5, 0.8])
            # sliding doors (face towards bed side = v1)
            Ln(u0, v1 - 0.04, (u0 + u1) / 2 + 0.05, v1 - 0.04, "t")
            Ln((u0 + u1) / 2 - 0.05, v1 - 0.09, u1, v1 - 0.09, "t")
            if detail:
                T((u0 + u1) / 2, v0 + 0.16, "WARDROBE", 1.35)
        elif kind == "shelf":
            R(u0, v0, u1, v1, F, fill=white)
            for k in range(1, 4):
                uu = u0 + (u1 - u0) * k / 4
                Ln(uu, v0, uu, v1, "hair")
            Ln(u0, (v0 + v1) / 2, u1, (v0 + v1) / 2, "hair", dash=[0.6, 0.6])
        elif kind == "kitchen":
            R(u0, v0, u1, v1, F, fill=white)
            # upper cabinets (dashed, 350 deep)
            Ln(u1 - 0.35, v0, u1 - 0.35, v1, "hair", dash=[1.2, 0.8])
            # fridge (under counter) v0..v0+0.6
            Ln(u0, v0 + 0.60, u1, v0 + 0.60, "xf")
            T((u0 + u1) / 2, v0 + 0.27, "FR", 1.4, INK)
            # sink v0+1.0..v0+1.6
            sb = R(u0 + 0.08, v0 + 1.00, u1 - 0.10, v0 + 1.50, "xf")
            R(u0 + 0.13, v0 + 1.05, u1 - 0.15, v0 + 1.45, "hair")
            C((u0 + u1) / 2 + 0.02, v0 + 1.25, 0.025, "hair")
            # hob (2 burner) v0+1.8..v0+2.4
            C((u0 + u1) / 2, v0 + 1.90, 0.10, "xf")
            C((u0 + u1) / 2, v0 + 2.20, 0.12, "xf")
            C((u0 + u1) / 2, v0 + 1.90, 0.05, "hair")
            C((u0 + u1) / 2, v0 + 2.20, 0.06, "hair")
        elif kind == "sofa":
            R(u0, v0, u1, v1, F, fill=white)
            R(u0, v0, u0 + 0.20, v1, "xf")              # back
            R(u0, v0, u1, v0 + 0.18, "xf")              # arms
            R(u0, v1 - 0.18, u1, v1, "xf")
            Ln(u0 + 0.20, (v0 + v1) / 2, u1, (v0 + v1) / 2, "hair")
        elif kind == "table":
            R(u0, v0, u1, v1, F, fill=white)
        elif kind == "desk":
            R(u0, v0, u1, v1, F, fill=white)
            # chair
            cu, cv = (u0 + u1) / 2, v1 + 0.30
            R(cu - 0.22, cv - 0.20, cu + 0.22, cv + 0.22, "xf", fill=white)
            Ln(cu - 0.22, cv + 0.16, cu + 0.22, cv + 0.16, "hair")
        elif kind == "dining":
            cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
            C(cu, cv, 0.35, F, fill=white)
            for du in (-0.50, 0.50):
                b = R(cu + du - 0.19, cv - 0.20, cu + du + 0.19, cv + 0.20, "xf", fill=white)
    # ---- bathroom ----
    bath = ubox(i, M.BATH_U0, sp.bath_v0, M.IR, M.IB)
    if detail:
        v.grid_fill(bath, 0.3, 0.3, "hair", LGREY, x0=bath.bounds[0], y0=bath.bounds[1])
    Ln(M.BATH_U0, sp.shower_v, M.BATH_U0 + 0.90, sp.shower_v, "t")          # glass screen
    Ln(M.BATH_U0 + 0.10, M.IB - 0.10, M.IR - 0.10, M.IB - 0.10, "xf")        # linear drain
    Ln(M.BATH_U0 + 0.10, M.IB - 0.06, M.IR - 0.10, M.IB - 0.06, "xf")
    C(M.IR - 0.35, M.IB - 0.30, 0.07, "xf")                                  # shower rose
    if detail:
        T((M.BATH_U0 + M.IR) / 2 + 0.25, sp.shower_v + 0.42, "SHOWER", 1.25, INK)
    wu, wv = sp.wc
    R(wu - 0.18, wv - 0.24, wu, wv + 0.24, "f", fill=white)                   # cistern
    bowl = [(wu - 0.18 + 0.42 * math.cos(math.radians(90 + 180 * k / 40)),
             wv + 0.185 * math.sin(math.radians(90 + 180 * k / 40))) for k in range(41)]
    gp = [M.to_global(i, a_, b_) for a_, b_ in bowl]
    v.pline(gp + [gp[0]], "f", fill=white)
    inner = [(wu - 0.20 + 0.32 * math.cos(math.radians(90 + 180 * k / 40)),
              wv + 0.13 * math.sin(math.radians(90 + 180 * k / 40))) for k in range(41)]
    gi = [M.to_global(i, a_, b_) for a_, b_ in inner]
    v.pline(gi + [gi[0]], "hair")
    bu, bv = sp.basin
    R(bu, bv - 0.25, bu + 0.42, bv + 0.25, "f", fill=white)
    R(bu + 0.10, bv - 0.18, bu + 0.36, bv + 0.18, "hair")
    C(bu + 0.23, bv, 0.025, "hair")
    C(bu + 0.06, bv, 0.03, "hair")
    if sp.accessible:
        # 1500 turning circle + grab rails (wall rail beside WC, drop-down rail)
        cu, cv = (M.BATH_U0 + M.IR) / 2, wv + 0.95
        x, y = M.to_global(i, cu, cv)
        v.circle(x, y, 0.75, "f", dash=[1.0, 0.7])
        Ln(wu - 0.03, wv + 0.30, wu - 0.03, wv - 0.45, "m")
        Ln(wu - 0.75, wv - 0.33, wu - 0.20, wv - 0.33, "m")
        if detail:
            T(cu, cv - 0.05, "Ø1500", 1.3, INK)
    if detail:
        b = ubox(i, M.BATH_U0 + 0.05, sp.bath_v0 + 0.05, M.IR - 0.05, M.IB - 0.05)
        v.shape(b, "hair", dash=[2.5, 1.0, 0.5, 1.0])


def draw_bar_plan(v, scale, clip=None, detail=True, furniture=True, hatch_walls=None):
    """Ground-floor plan of the residential block (cut at ~1.2 m)."""
    ext, part = bar_walls()
    cols = unary_union(bar_columns())
    slab = veranda_slab()
    scr = unary_union(screens())
    if clip is not None:
        ext, part, cols, slab, scr = (g.intersection(clip) for g in (ext, part, cols, slab, scr))
        v.c.saveState()
        v.clip_shape(clip)
    # veranda paving
    v.shape(slab, None, fill=PAVE)
    v.grid_fill(slab, 0.6, 0.6, "hair", PAVE_D, x0=M.GRID_X[0], y0=M.GRID_Y["B"])
    v.shape(slab, "t")
    # units floor (white) is paper
    for i in range(1, M.N_UNITS + 1):
        if furniture:
            furn(v, i, detail)
    # walls
    if hatch_walls is None:
        hatch_walls = scale <= 50
    if hatch_walls:
        v.shape(ext, None, fill=POCHE50)
        v.hatch(ext, 45, 0.9, "xf")
        v.shape(part, None, fill=POCHE50)
        v.hatch(part, 45, 0.9, "xf")
        v.shape(ext, "h"); v.shape(part, "m")
    else:
        v.shape(ext, "m", fill=POCHE)
        v.shape(part, "t", fill=POCHE)
    v.shape(cols, "t", fill=INK)
    # screens (perforated block)
    v.shape(scr, "t", fill=white)
    v.hatch(scr, 45, 0.6 if scale <= 50 else 0.5, "hair")
    v.hatch(scr, -45, 0.6 if scale <= 50 else 0.5, "hair")
    # openings
    for i in range(1, M.N_UNITS + 1):
        for op in M.unit_openings(i):
            g = opening_box(i, op)
            if clip is not None and not g.intersects(clip):
                continue
            if op.kind == "window":
                draw_window(v, i, op, scale)
            elif op.kind == "louvre":
                draw_high_window(v, i, op)
            elif op.kind == "door":
                draw_door(v, i, op, scale)
            elif op.kind == "slide":
                draw_slider(v, i, op)
    if clip is not None:
        v.c.restoreState()


# ================================================================ SITE ====
def footprints():
    """Named footprint polygons (outer faces) for diagrams."""
    return dict(
        bar=box(M.BAR_X0, M.BAR_Y0, M.BAR_X1, M.BAR_Y1),
        veranda=box(M.BAR_X0, M.PLINTH_Y0, M.BAR_X1, M.BAR_Y0),
        pavilion=box(M.PAV_X0, M.PAV_Y0, M.PAV_X1, M.PAV_Y1),
        canopy=box(M.PAV_X0, M.PAV_Y1, M.PAV_X1, M.PAV_GY[2] + M.COL / 2),
        security=box(*M.SEC),
        bikes=box(*M.BIKES),
        refuse=box(*M.REFUSE),
        aisle=box(*M.AISLE),
        bays=unary_union([box(b[0], b[1], b[2], b[3]) for b in M.BAYS]),
        ramp=box(M.RAMP_TOP_LANDING[0], M.RAMP_Y0, M.RAMP_BOT_LANDING[1], M.RAMP_Y1),
        pergola=box(M.PERGOLA[0], M.PERGOLA[1], M.PERGOLA[0] + M.PERGOLA[2],
                    M.PERGOLA[1] + M.PERGOLA[3]),
    )


def site_base(v, ghost=True, road=True, labels=True, size=1.6):
    """Common base for analysis diagrams: road, boundary, footprints."""
    W, D = M.SITE_W, M.SITE_D
    if road:
        v.rect(-1.0, -M.VERGE - M.ROAD_W, W + 1.0, -M.VERGE, None, fill=rgb("#e6e6e6"))
        v.line(-1.0, -M.VERGE - M.ROAD_W / 2, W + 1.0, -M.VERGE - M.ROAD_W / 2, "f", white,
               dash=[3, 2])
        v.rect(-1.0, -M.VERGE, W + 1.0, 0, None, fill=rgb("#eef0ea"))
        v.line(-1.0, -M.VERGE, W + 1.0, -M.VERGE, "f", GREY)
        if labels:
            v.text(W / 2, -M.VERGE - M.ROAD_W / 2 - 0.75, "ACCESS ROAD (urban collector, assumed)",
                   size, "Sans-B", anchor="c", color=GREY)
    fp = footprints()
    if ghost:
        for k in ("veranda", "canopy", "aisle", "bays", "ramp", "pergola", "bikes", "refuse"):
            v.shape(fp[k], "hair", fill=rgb("#f1f1f1"), color=LGREY)
        for k in ("bar", "pavilion", "security"):
            v.shape(fp[k], "f", fill=rgb("#d6d6d6"), color=GREY)
    v.rect(0, 0, W, D, "m", dash=[4, 1, 1, 1])
    return fp
