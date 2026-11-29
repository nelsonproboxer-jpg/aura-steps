"""Pavilion, security post and site works - all from model.py."""
import math
from shapely.geometry import box, Point
from shapely.ops import unary_union
import model as M
import geom as G
from cad import (INK, GREY, LGREY, POCHE, POCHE50, PAVE, PAVE_D, GRASS, GRASS_D, TREE,
                 TREE_D, WATER, WIND, ACCENT, white, rgb, view_arrow)

h = M.T_EXT / 2
LAWN = rgb("#e6eedb")
PLANT = rgb("#d5e3c4")
ASPH = rgb("#e4e4e2")
GRASSPAVE = rgb("#e9efe0")


# ---------------------------------------------------------- generic bits --
def op_box(op):
    ax, line, a0, a1 = op[0], op[1], op[2], op[3]
    if ax == "y":
        return box(a0, line - h - 0.01, a1, line + h + 0.01)
    return box(line - h - 0.01, a0, line + h + 0.01, a1)


def draw_opening(v, op, inward, scale=100):
    """inward = +1/-1 : direction (normal to wall) pointing into the room."""
    ax, line, a0, a1, sill, head, kind, lab = op
    b = op_box(op)
    x0, y0, x1, y1 = b.bounds
    if kind == "high":
        v.shape(box(x0, y0 + 0.01, x1, y1 - 0.01) if ax == "y" else box(x0 + 0.01, y0, x1 - 0.01, y1),
                "f", dash=[1.2, 0.8])
        return
    if kind == "window":
        if ax == "y":
            v.line(x0, line - 0.02, x1, line - 0.02, "f"); v.line(x0, line + 0.02, x1, line + 0.02, "f")
            v.line(x0, y0 + 0.01, x0, y1 - 0.01, "f"); v.line(x1, y0 + 0.01, x1, y1 - 0.01, "f")
        else:
            v.line(line - 0.02, y0, line - 0.02, y1, "f"); v.line(line + 0.02, y0, line + 0.02, y1, "f")
            v.line(x0 + 0.01, y0, x1 - 0.01, y0, "f"); v.line(x0 + 0.01, y1, x1 - 0.01, y1, "f")
        return
    if kind == "slide":
        w = a1 - a0
        # two panels, offset
        if ax == "y":
            v.rect(a0, line - 0.04, a0 + w / 2 + 0.05, line - 0.005, "f", fill=white)
            v.rect(a0 + w / 2 - 0.05, line + 0.005, a1, line + 0.04, "f", fill=white)
        else:
            v.rect(line - 0.04, a0, line - 0.005, a0 + w / 2 + 0.05, "f", fill=white)
            v.rect(line + 0.005, a0 + w / 2 - 0.05, line + 0.04, a1, "f", fill=white)
        return
    # hinged doors ("door" opens to inward side, "door_out" to the other side)
    d = inward if kind == "door" else -inward
    w = a1 - a0
    if ax == "y":
        face = line + d * h
        hx = a0 if lab == "L" else a1
        sgn = 1 if lab == "L" else -1
        v.rect(min(hx, hx + sgn * 0.04), min(face, face + d * w), max(hx, hx + sgn * 0.04),
               max(face, face + d * w), "f", fill=white)
        # arc from closed (along wall towards other jamb) to open (perpendicular)
        a_closed = 0 if sgn > 0 else 180
        a_open = 90 if d > 0 else 270
        lo, hi = sorted((a_closed, a_open))
        if hi - lo > 180:
            lo, hi = hi, lo + 360
        v.arc(hx, face, w, lo, hi, "xf")
    else:
        face = line + d * h
        hy = a0 if lab == "S" else a1
        sgn = 1 if lab == "S" else -1
        v.rect(min(face, face + d * w), min(hy, hy + sgn * 0.04), max(face, face + d * w),
               max(hy, hy + sgn * 0.04), "f", fill=white)
        a_closed = 90 if sgn > 0 else 270
        a_open = 0 if d > 0 else 180
        lo, hi = sorted((a_closed, a_open))
        if hi - lo > 180:
            lo, hi = hi, lo + 360
        v.arc(face, hy, w, lo, hi, "xf")


# ------------------------------------------------------------- pavilion --
def pav_rooms():
    gx, gy = M.PAV_GX, M.PAV_GY
    i0, i1 = gy[0] + h, gy[1] - h
    s = M.PAV_WC_SPLIT
    return dict(
        common=box(gx[0] + h, i0, gx[1] - h, i1),
        laundry=box(gx[1] + h, i0, gx[2] - h, i1),
        wc=box(gx[2] + h, s, gx[3] - h, i1),
        store=box(gx[2] + h, i0, gx[3] - h, s - M.T_INT),
    )


def pav_walls():
    outer = box(M.PAV_X0, M.PAV_Y0, M.PAV_X1, M.PAV_Y1)
    walls = outer.difference(unary_union(list(pav_rooms().values())))
    holes = [op_box(o) for o in M.PAV_OPENINGS if o[4] < 1.2]
    return walls.difference(unary_union(holes))


def pav_columns():
    cols = []
    for x in M.PAV_GX:
        for y in M.PAV_GY:
            cols.append(box(x - M.COL / 2, y - M.COL / 2, x + M.COL / 2, y + M.COL / 2))
    return unary_union(cols)


def pav_inward(op):
    ax, line = op[0], op[1]
    if ax == "y":
        return -1 if line == M.PAV_GY[1] else 1
    return -1 if line == M.PAV_GX[3] else 1


def draw_pavilion(v, scale=100, furniture=True, labels=True):
    rooms = pav_rooms()
    canopy = box(M.PAV_X0, M.PAV_Y1, M.PAV_X1, M.PAV_GY[2] + M.COL / 2)
    v.shape(canopy, None, fill=PAVE)
    v.grid_fill(canopy, 0.6, 0.6, "hair", PAVE_D, x0=M.PAV_GX[0], y0=M.PAV_GY[1])
    v.shape(canopy, "f")
    # wc floor tiles
    v.grid_fill(rooms["wc"], 0.3, 0.3, "hair", LGREY)
    v.grid_fill(rooms["laundry"], 0.3, 0.3, "hair", LGREY)
    if furniture:
        pav_furniture(v)
    w = pav_walls()
    v.shape(w, "m", fill=POCHE)
    v.shape(pav_columns(), "t", fill=INK)
    for o in M.PAV_OPENINGS:
        draw_opening(v, o, pav_inward(o), scale)
    if labels:
        r = rooms
        for k, name, sub in (("common", "COMMON ROOM", f"{r['common'].area:.1f} m²"),
                             ("laundry", "LAUNDRY", f"{r['laundry'].area:.1f} m²"),
                             ("wc", "ACC. WC", f"{r['wc'].area:.1f} m²"),
                             ("store", "STORE", "")):
            c = r[k].centroid
            dy = {"common": 0.55, "laundry": -0.05, "wc": -0.55, "store": 0.25}[k]
            v.text(c.x, c.y + dy, name, 1.9 if k == "common" else 1.5, "Sans-B", anchor="c")
            if sub:
                v.text(c.x, c.y + dy - 0.42, sub, 1.45, anchor="c", color=GREY)


def pav_furniture(v):
    F = "xf"
    r = pav_rooms()
    x0, y0, x1, y1 = r["common"].bounds
    # sofas (L) + coffee table near west wall, study/dining table east
    v.rect(x0, y0 + 0.9, x0 + 0.85, y0 + 3.0, F, fill=white)
    v.rect(x0, y0 + 0.9, x0 + 0.2, y0 + 3.0, "hair")
    v.rect(x0 + 0.85, y0, x0 + 2.6, y0 + 0.85, F, fill=white)
    v.rect(x0 + 0.85, y0, x0 + 2.6, y0 + 0.2, "hair")
    v.rect(x0 + 1.25, y0 + 1.3, x0 + 2.15, y0 + 2.1, F, fill=white)
    tx, ty = x0 + 4.05, y0 + 2.15
    v.rect(tx - 0.9, ty - 0.45, tx + 0.9, ty + 0.45, F, fill=white)
    for dx in (-0.55, 0.0, 0.55):
        for sy in (-1, 1):
            cy = ty + sy * 0.68
            v.rect(tx + dx - 0.2, cy - 0.2, tx + dx + 0.2, cy + 0.2, "hair", fill=white)
    # tea counter on east wall
    v.rect(x1 - 0.6, y0 + 0.15, x1, y0 + 1.95, F, fill=white)
    v.circle(x1 - 0.3, y0 + 0.65, 0.16, "hair")
    # laundry: 2 washers + dryer on west wall, sink + folding counter on east wall
    lx0, ly0, lx1, ly1 = r["laundry"].bounds
    for k, lab in enumerate(("W", "W", "D")):
        yy = ly0 + 0.15 + k * 0.62
        v.rect(lx0, yy, lx0 + 0.6, yy + 0.6, F, fill=white)
        v.circle(lx0 + 0.3, yy + 0.3, 0.2, "hair")
        v.text(lx0 + 0.3, yy + 0.22, lab, 1.2, "Sans-B", anchor="c")
    v.rect(lx1 - 0.6, ly0 + 0.15, lx1, ly0 + 2.35, F, fill=white)
    v.rect(lx1 - 0.5, ly0 + 0.3, lx1 - 0.1, ly0 + 0.8, "hair")
    # accessible WC
    wx0, wy0, wx1, wy1 = r["wc"].bounds
    wu, wv = wx1, wy0 + 1.70
    v.rect(wu - 0.18, wv - 0.24, wu, wv + 0.24, F, fill=white)
    pts = [(wu - 0.18 + 0.42 * math.cos(math.radians(90 + 180 * k / 30)),
            wv + 0.185 * math.sin(math.radians(90 + 180 * k / 30))) for k in range(31)]
    v.pline(pts + [pts[0]], F, fill=white)
    v.line(wu - 0.03, wv + 0.3, wu - 0.03, wv - 0.45, "m")
    v.line(wu - 0.75, wv - 0.33, wu - 0.2, wv - 0.33, "m")
    v.rect(wx0, wy0 + 0.55, wx0 + 0.42, wy0 + 1.05, F, fill=white)
    v.circle((wx0 + wx1) / 2, wy0 + 0.95, 0.75, "xf", dash=[1.0, 0.7])
    # store shelving
    sx0, sy0, sx1, sy1 = r["store"].bounds
    v.rect(sx0, sy0, sx0 + 0.45, sy1, F, dash=[1.0, 0.6])
    v.rect(sx0, sy0, sx1, sy0 + 0.45, F, dash=[1.0, 0.6])


# ------------------------------------------------------------- security --
def sec_walls():
    x0, y0, x1, y1 = M.SEC
    t = M.T_EXT
    w = box(x0, y0, x1, y1).difference(box(x0 + t, y0 + t, x1 - t, y1 - t))
    holes = [op_box(o) for o in M.SEC_OPENINGS if o[4] < 1.2]
    return w.difference(unary_union(holes))


def draw_security(v, labels=True):
    x0, y0, x1, y1 = M.SEC
    t = M.T_EXT
    # desk under south window + chair
    v.rect(x0 + t + 0.3, y0 + t, x1 - t - 0.3, y0 + t + 0.5, "xf", fill=white)
    v.rect((x0 + x1) / 2 - 0.2, y0 + t + 0.65, (x0 + x1) / 2 + 0.2, y0 + t + 1.05, "xf", fill=white)
    v.shape(sec_walls(), "m", fill=POCHE)
    for (cx, cy) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        ix = cx + (t / 2 if cx == x0 else -t / 2)
        iy = cy + (t / 2 if cy == y0 else -t / 2)
        v.rect(ix - t / 2, iy - t / 2, ix + t / 2, iy + t / 2, None, fill=INK)
    for o in M.SEC_OPENINGS:
        ax, line = o[0], o[1]
        inward = (1 if line < (y0 + y1) / 2 else -1) if ax == "y" else (1 if line < (x0 + x1) / 2 else -1)
        draw_opening(v, o, inward)
    if labels:
        v.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.05, "SECURITY", 1.4, "Sans-B", anchor="c")


# ---------------------------------------------------------- site works --
def boundary():
    t = M.BWALL_T
    W, D = M.SITE_W, M.SITE_D
    full = unary_union([box(0, 0, t, D), box(0, D - t, W, D), box(W - t, 0, W, D)])
    front = box(t, 0, W - t, t).difference(unary_union([
        box(M.PED_GATE[0], -0.1, M.PED_GATE[1], t + 0.1),
        box(M.VEH_GATE[0], -0.1, M.VEH_GATE[1], t + 0.1)]))
    return full, front


def paving():
    p = [box(*r) for r in M.PATHS]
    steps = [box(x0, M.PLINTH_Y0 - M.STEP_PROJ, x1, M.PLINTH_Y0) for x0, x1 in M.STEPS]
    pergola_pad = box(M.PERGOLA[0] - 0.3, M.PERGOLA[1] - 0.3, M.PERGOLA[0] + M.PERGOLA[2] + 0.3,
                      M.PERGOLA[1] + M.PERGOLA[3] + 0.3)
    rear_apron = box(M.BAR_X0, M.BAR_Y1, M.BAR_X1, M.BAR_Y1 + 0.6)
    pav_apron = box(M.PAV_X0, M.PAV_Y0 - 0.6, M.PAV_X1, M.PAV_Y0)
    end_aprons = unary_union([box(M.BAR_X0 - 0.6, M.BAR_Y0, M.BAR_X0, M.BAR_Y1 + 0.6),
                              box(M.BAR_X1, M.BAR_Y0, M.BAR_X1 + 0.6, M.BAR_Y1 + 0.6)])
    return unary_union(p + [pergola_pad]), unary_union(steps), unary_union(
        [rear_apron, pav_apron, end_aprons])


def hard_areas():
    pav, steps, aprons = paving()
    fp = G.footprints()
    return unary_union([pav, steps, aprons, fp["aisle"], fp["bays"], fp["refuse"],
                        fp["ramp"], fp["bar"], fp["veranda"], fp["pavilion"], fp["canopy"],
                        fp["security"], fp["bikes"]])


def draw_site_plan(v, labels=True):
    W, D = M.SITE_W, M.SITE_D
    site = box(0, 0, W, D)
    fp = G.footprints()
    pav, steps, aprons = paving()
    # 1 soft landscape everywhere first
    soft = site.difference(hard_areas())
    v.shape(soft, None, fill=LAWN)
    v.stipple(soft, 0.12, 0.07, GRASS_D, seed=11)
    # planting beds / hedges inside boundary (W, N, E + front)
    t = M.BWALL_T
    beds = unary_union([box(t, t, 0.85, D - t), box(t, D - 0.85, W - t, D - t),
                        box(W - 0.85, M.AISLE[3] + 1.0, W - t, D - t),
                        box(t, t, M.PED_GATE[0] - 0.3, 0.75)]).difference(hard_areas())
    v.shape(beds, None, fill=PLANT)
    v.stipple(beds, 0.6, 0.09, TREE_D, seed=4)
    # 2 hard surfaces
    v.shape(pav, None, fill=PAVE)
    v.grid_fill(pav, 0.6, 0.3, "hair", PAVE_D, x0=0, y0=0)
    v.shape(pav, "f", color=GREY)
    v.shape(aprons, "f", fill=rgb("#ecebe6"), color=GREY)
    aisle = fp["aisle"].difference(fp["veranda"])
    v.shape(aisle, None, fill=ASPH)
    v.grid_fill(aisle, 0.2, 0.1, "hair", LGREY, x0=0, y0=0)
    v.shape(aisle, "f", color=GREY)
    bays = fp["bays"]
    v.shape(bays, None, fill=GRASSPAVE)
    v.grid_fill(bays, 0.4, 0.4, "hair", GRASS_D)
    for (x0, y0, x1, y1, lab) in M.BAYS:
        v.rect(x0, y0, x1, y1, "t", color=INK)
        v.line(x1 - 0.6, y0 + 0.4, x1 - 0.6, y1 - 0.4 - (1.2 if lab == "P3" else 0), "m")   # wheel stop
        v.text((x0 + x1) / 2 - 0.4, (y0 + y1) / 2 - 0.2 + (0.55 if lab == "P3" else 0), lab, 2.2,
               "Sans-B", anchor="c", color=GREY)
        if lab == "P3":
            tz = box(x0, y1 - 1.2, x1, y1)
            v.shape(tz, None, fill=white)
            v.hatch(tz, 45, 0.9, "f", WIND)
            v.text((x0 + x1) / 2, y0 + 0.45, "ACCESSIBLE BAY 2400 + 1200 TRANSFER", 1.3,
                   "Sans-B", anchor="c", color=WIND)
    # 3 steps + ramp
    for x0, x1 in M.STEPS:
        for k in range(3):
            yy = M.PLINTH_Y0 - k * M.TREAD
            v.line(x0, yy, x1, yy, "t")
        v.rect(x0, M.PLINTH_Y0 - M.STEP_PROJ, x1, M.PLINTH_Y0, "t")
        view_arrow(v, [((x0 + x1) / 2, M.PLINTH_Y0 - M.STEP_PROJ + 0.08),
                       ((x0 + x1) / 2, M.PLINTH_Y0 - 0.05)], 0.18, INK, 1.0)
        v.text((x0 + x1) / 2 + 0.15, M.PLINTH_Y0 - M.STEP_PROJ - 0.38, "3R UP", 1.3, anchor="c")
    ramp = fp["ramp"]
    v.shape(ramp, "t", fill=rgb("#efece4"))
    v.line(M.RAMP_TOP_LANDING[1], M.RAMP_Y0, M.RAMP_TOP_LANDING[1], M.RAMP_Y1, "t")
    v.line(M.RAMP_RUN[1], M.RAMP_Y0, M.RAMP_RUN[1], M.RAMP_Y1, "t")
    for yy in (M.RAMP_Y0 + 0.05, M.RAMP_Y1 - 0.05):
        v.line(M.RAMP_TOP_LANDING[0], yy, M.RAMP_BOT_LANDING[1] - 0.3, yy, "f", dash=[2, 0.6])
    ym = (M.RAMP_Y0 + M.RAMP_Y1) / 2
    view_arrow(v, [(M.RAMP_RUN[1] - 0.2, ym), (M.RAMP_RUN[0] + 0.2, ym)], 0.25, INK, 1.4)
    v.text((M.RAMP_RUN[0] + M.RAMP_RUN[1]) / 2, ym + 0.15, "RAMP 1:12 UP", 1.5, "Sans-B", anchor="c")
    # 4 buildings
    G.draw_bar_plan(v, 100, detail=False)
    draw_pavilion(v, labels=labels)
    draw_security(v, labels=labels)
    # roof overhang outlines (dashed)
    for r in (M.roof_bar(), M.roof_pav()):
        v.rect(*r, "f", dash=[2.2, 1.0])
    sx0, sy0, sx1, sy1 = M.SEC
    v.rect(sx0 - 0.45, sy0 - 0.45, sx1 + 0.45, sy1 + 0.45, "f", dash=[2.2, 1.0])
    # bike shelter: stands + roof outline
    bx0, by0, bx1, by1 = M.BIKES
    v.rect(bx0, by0, bx1, by1, "f", dash=[2.2, 1.0])
    for k in range(3):
        xx = bx0 + 0.45 + k * 0.75
        v.line(xx, by0 + 0.35, xx, by1 - 0.35, "m")
    v.text((bx0 + bx1) / 2, by1 + 0.25, "BICYCLES (6)", 1.3, "Sans-B", anchor="c")
    # refuse enclosure: screen walls N, E, S; open to the aisle (W)
    rx0, ry0, rx1, ry1 = M.REFUSE
    rw = unary_union([box(rx0, ry1 - 0.15, rx1, ry1), box(rx1 - 0.15, ry0, rx1, ry1),
                      box(rx0, ry0, rx1, ry0 + 0.15)])
    v.shape(rw, "t", fill=white)
    v.hatch(rw, 45, 0.5, "hair"); v.hatch(rw, -45, 0.5, "hair")
    for k in range(4):
        xx = rx0 + 0.35 + k * 0.85
        v.rect(xx, ry0 + 0.3, xx + 0.58, ry0 + 1.02, "xf", fill=white)
    v.text((rx0 + rx1) / 2, ry0 + 0.62, "REFUSE (4 x 240 L)", 1.25, "Sans-B", anchor="c")
    # pergola: posts + slats + benches
    px, py, pw, pd = M.PERGOLA
    for (xx, yy) in ((px, py), (px + pw, py), (px, py + pd), (px + pw, py + pd)):
        v.rect(xx - 0.1, yy - 0.1, xx + 0.1, yy + 0.1, None, fill=INK)
    v.rect(px, py, px + pw, py + pd, "t")
    yy = py + 0.25
    while yy < py + pd - 0.05:                       # timber slats overhead (dashed)
        v.line(px, yy, px + pw, yy, "hair", dash=[1.2, 0.6])
        yy += 0.25
    for yy in (py + 0.30, py + pd - 0.30 - 0.45):     # two benches + table
        v.rect(px + 0.6, yy, px + pw - 0.6, yy + 0.45, "f", fill=white)
    v.rect(px + 0.9, py + pd / 2 - 0.4, px + pw - 0.9, py + pd / 2 + 0.4, "f", fill=white)
    # 5 trees (canopy over everything)
    for k, (x, y, r) in enumerate(M.TREES):
        v.tree(x, y, r, seed=k + 3)
    # 6 boundary walls + gates
    full, front = boundary()
    v.shape(full, "t", fill=POCHE)
    v.shape(front, "t", fill=white)
    v.hatch(front, 90, 0.6, "hair")
    g0, g1 = M.VEH_GATE
    v.line(g0, 0.11, g1, 0.11, "h")
    v.line(g1, 0.32, g1 + (g1 - g0), 0.32, "f", dash=[1.6, 0.8])
    v.text((g0 + g1) / 2, -0.55, "VEHICLE GATE 4500 (sliding)", 1.45, "Sans-B", anchor="c")
    p0, p1 = M.PED_GATE
    w = (p1 - p0) / 2
    for hx, sgn in ((p0, 1), (p1, -1)):
        v.line(hx, t, hx, t + w, "t")
        v.arc(hx, t, w, 0 if sgn > 0 else 90, 90 if sgn > 0 else 180, "xf")
    v.text((p0 + p1) / 2, -0.55, "PEDESTRIAN GATE 1500", 1.45, "Sans-B", anchor="c")
    # 7 services: RWT, soakaway, drains, ICs
    tx, ty, tr = M.TANK
    v.circle(tx, ty, tr, "t", fill=WATER, color=WIND)
    v.text(tx, ty + 0.05, "RWT", 1.3, "Sans-B", anchor="c", color=WIND)
    v.text(tx, ty - 0.35, "10 000 L", 1.1, anchor="c", color=WIND)
    sx, sy, sr = M.SOAKAWAY
    v.circle(sx, sy, sr, "t", fill=WATER, color=WIND)
    v.text(sx, sy - 0.2, "SA", 1.3, "Sans-B", anchor="c", color=WIND)
    # surface-water drain along the rear apron + east side to the road
    yd = M.BAR_Y1 + 0.75
    v.pline([(M.BAR_X0 - 0.75, yd), (sx - sr, yd)], 0.35, WIND, dash=[1.4, 0.6])
    # foul drain: wet cores on grids 2,4,6 -> rear collector -> east side -> public sewer
    fd = M.BAR_Y1 + 1.35
    pts = [(M.GRID_X[1], fd), (M.GRID_X[5], fd), (M.BAR_X1 + 1.0, fd), (M.BAR_X1 + 1.0, 11.5)]
    v.pline(pts, 0.35, ACCENT, dash=[2.4, 0.6, 0.5, 0.6])
    for x in (M.GRID_X[1], M.GRID_X[3], M.GRID_X[5]):
        v.rect(x - 0.3, fd - 0.3, x + 0.3, fd + 0.3, "f", fill=white, color=ACCENT)
        v.line(x, M.BAR_Y1, x, fd - 0.3, 0.3, ACCENT, dash=[1.0, 0.5])
        v.text(x + 0.42, fd - 0.18, "IC", 1.2, "Sans-B", color=ACCENT)
    v.text(M.BAR_X1 + 1.25, 12.3, "to public sewer", 1.2, color=ACCENT, rot=90)


def spot_levels(v):
    pts = [
        (M.GRID_X[1] + 0.6, M.GRID_Y["A"] + 1.25, f"+{M.LV_FFL:.3f}", "veranda"),
        (5.2, 6.75, f"+{M.LV_PAV:.3f}", "canopy"),
        (11.2, 11.0, "±0.000", "courtyard"),
        (21.0, 1.2, f"{M.LV_GATE:+.3f}", "gate"),
        (16.4, 6.4, "±0.000", ""),
        (9.0, M.BAR_Y1 + 1.0, f"+{M.LV_REAR:.3f} rear strip", ""),
        (M.RAMP_BOT_LANDING[0] + 0.25, M.RAMP_Y0 + 0.75, "±0.000", ""),
        (M.RAMP_TOP_LANDING[0] + 0.25, M.RAMP_Y0 + 0.75, f"+{M.LV_FFL:.3f}", ""),
    ]
    for x, y, lab, note in pts:
        v.level(x, y, lab, 1.6, note)
