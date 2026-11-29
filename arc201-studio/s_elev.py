"""A-08 South + North elevations, A-09 East + West elevations (+ pavilion), all 1:100."""
import math
from shapely.geometry import Polygon, box
import model as M
from s_sections import Sec, level, callouts, tree_elev
from cad import (Sheet, View, scale_bar, view_title, notes_block, INK, GREY, LGREY, WIND,
                 TREE_D, white, rgb)

F, WP, T = M.LV_FFL, M.LV_WALLPLATE, M.TAN
ZE = WP - M.EAVE * T                       # eave underside
ZR = M.ridge_level_bar()                   # ridge underside
RT = M.ROOF_T
WALL = rgb("#fbfaf7")
PLINTH = rgb("#c9c3b8")
SHADE = rgb("#dcdcdc")
SHADE2 = rgb("#cbcbcb")
GLASS = rgb("#dbe5ec")
ROOFC = rgb("#e7e1d8")
ROOFR = rgb("#b5a99b")
TIMBER = rgb("#e9dcc6")


# ----------------------------------------------------------- components --
def window(sc, h0, h1, z0, z1, mull=True, glass=GLASS):
    sc.r(h0 - 0.05, z0 - 0.06, h1 + 0.05, z0, "f", fill=white)          # sill
    sc.r(h0, z0, h1, z1, "t", fill=glass)
    sc.r(h0 + 0.05, z0 + 0.05, h1 - 0.05, z1 - 0.05, "hair")
    if mull:
        hm = (h0 + h1) / 2
        sc.l(hm, z0, hm, z1, "f")
    # fly screen hint
    sc.v.hatch(box(min(h0, h1) + 0.05, z0 + 0.05, max(h0, h1) - 0.05, z1 - 0.05), 90, 3.0, "hair", rgb("#c8d3da"))


def louvre(sc, h0, h1, z0, z1):
    sc.r(h0, z0, h1, z1, "t", fill=GLASS)
    n = max(3, int((z1 - z0) / 0.1))
    for k in range(1, n):
        z = z0 + k * (z1 - z0) / n
        sc.l(h0, z, h1, z, "hair")


def door(sc, h0, h1, z0, z1, fan=True, hinge_left=True):
    sc.r(h0, z0, h1, z1, "t", fill=TIMBER)
    sc.r(h0 + 0.08, z0 + 0.15, h1 - 0.08, z1 - 0.12, "hair")
    hx = h1 - 0.12 if hinge_left else h0 + 0.12
    sc.v.circle(hx, z0 + 1.0, 0.03, "hair", fill=INK)
    if fan:
        sc.r(h0, z1, h1, z1 + 0.30, "t", fill=white)
        for k in range(1, 5):
            sc.l(h0, z1 + k * 0.06, h1, z1 + k * 0.06, "hair")


def roof_face(sc, pts, ribs="v"):
    poly = Polygon(pts)
    sc.v.shape(poly, None, fill=ROOFC)
    if ribs == "v":
        sc.v.hatch(poly, 90, 2.0, "hair", ROOFR)
    sc.v.shape(poly, "m")


def fascia(sc, h0, h1, z):
    sc.r(h0, z, h1, z + RT + 0.02, "t", fill=white)
    sc.r(h0, z + 0.03, h1, z + 0.16, "hair")                             # gutter line


def downpipe(sc, h, z0, z1):
    sc.r(h - 0.05, z0, h + 0.05, z1, "f", fill=white)
    sc.r(h - 0.08, z0, h + 0.08, z0 + 0.08, "f", fill=white)


def ground(sc, h0, h1, z=0.0):
    sc.l(h0, z, h1, z, "x")
    poly = box(h0, z - 0.35, h1, z)
    sc.v.hatch(poly, 45, 1.6, "hair", GREY)


def ghost_tree(sc, h, z0, height, r):
    """Tree in front of a facade: drawn as a light outline so the facade stays readable."""
    n = 30
    pts = [(h + r * (0.93 + 0.07 * math.sin(k * 2.1)) * math.cos(2 * math.pi * k / n),
            z0 + height - r + r * 0.85 * (0.93 + 0.07 * math.sin(k * 2.1)) * math.sin(2 * math.pi * k / n))
           for k in range(n)]
    sc.v.pline(pts, "f", TREE_D, closed=True, dash=[1.4, 0.8])
    sc.l(h, z0, h, z0 + height - 1.9 * r, "f", TREE_D, dash=[1.4, 0.8])


def unit_ops(i, wall):
    out = []
    for op in M.unit_openings(i):
        if op.wall != wall:
            continue
        a, _ = M.to_global(i, op.u0, 0)
        b, _ = M.to_global(i, op.u1, 0)
        out.append((op, min(a, b), max(a, b), M.unit_origin(i)[2]))
    return out


def grid_row(sc, hs, labels, zb=-1.25):
    for h, lab in zip(hs, labels):
        sc.l(h, zb + 0.3, h, -0.35, "xf", GREY, dash=[6, 1.2, 1, 1.2])
        sc.v.grid_bubble(h, zb, lab, r_mm=2.6, size=2.2)


def levels_left(s, sc, h_edge, items):
    X = sc.P(h_edge, 0)[0]
    for it in items:
        z, lab = it[0], it[1]
        level(s, X, sc.P(0, z)[1], lab, below=(len(it) > 2 and it[2]))


# ===================================================== SOUTH ELEVATION ====
def south(s, ox, oy):
    sc = Sec(s, ox, oy, 0.6)
    H = lambda x: x
    ground(sc, 0.6, 29.4)
    tree_elev(sc, 1.05, 0.0, 6.2, 1.55)
    tree_elev(sc, 28.95, 0.0, 6.2, 1.5)
    x0, x1 = M.BAR_X0, M.BAR_X1
    # recessed front wall in shade (behind the veranda)
    sc.r(x0, F, x1, WP - M.RING_BEAM, None, fill=SHADE)
    for i in range(1, M.N_UNITS + 1):
        for op, a, b, m in unit_ops(i, "front"):
            if op.kind == "window":
                window(sc, a, b, F + op.sill, F + op.head, glass=rgb("#cdd8df"))
            elif op.kind == "door":
                door(sc, a, b, F, F + op.head, hinge_left=not m)
    # screens end-on (150 x 2100)
    for x in M.GRID_X[1:-1]:
        sc.r(x - 0.075, F, x + 0.075, F + 2.1, "f", fill=SHADE2)
    # columns + beam (in front, lit)
    for x in M.GRID_X:
        sc.r(x - M.COL / 2, F, x + M.COL / 2, WP - M.RING_BEAM, "t", fill=WALL)
    sc.r(x0, WP - M.RING_BEAM, x1, WP, "t", fill=WALL)
    # shadow of eave onto beam/columns top
    sc.r(x0, WP - 0.25, x1, WP - M.RING_BEAM, None, fill=rgb("#efefef"))
    # plinth
    sc.r(x0, 0.0, x1, F, "t", fill=PLINTH)
    for z in (0.15, 0.30):
        sc.l(x0, z, x1, z, "hair", GREY)
    # steps
    for (a, b) in M.STEPS:
        sc.r(a, 0, b, F, "t", fill=rgb("#e6e1d8"))
        for k in range(1, 3):
            sc.l(a, k * M.RISER, b, k * M.RISER, "f")
    # ramp side face + handrail
    t0, t1 = M.RAMP_TOP_LANDING
    r0, r1 = M.RAMP_RUN
    b1 = M.RAMP_BOT_LANDING[1]
    sc.poly([(t0, 0), (t0, F), (t1, F), (r1, 0)], "t", fill=rgb("#e6e1d8"))
    rail = [(t0, F + 0.9), (t1, F + 0.9), (r1, 0.9), (b1, 0.9)]
    sc.v.pline(rail, "m")
    sc.v.pline([(t0, F + 0.6), (t1, F + 0.6), (r1, 0.6), (b1, 0.6)], "f")
    for k in range(0, 8):
        hh = t0 + 0.05 + k * (b1 - 0.1 - t0) / 7
        zb = F if hh <= t1 else (max(0.0, F - (hh - t1) / 12) if hh <= r1 else 0.0)
        sc.l(hh, zb, hh, zb + 0.9, "f")
    # roof
    fascia(sc, x0 - M.EAVE, x1 + M.EAVE, ZE)
    half = (M.BAR_Y1 + M.EAVE - (M.GRID_Y["A"] - M.COL / 2 - M.EAVE)) / 2
    roof_face(sc, [(x0 - M.EAVE, ZE + RT + 0.02), (x1 + M.EAVE, ZE + RT + 0.02),
                   (x1 + M.EAVE - half, ZR + RT), (x0 - M.EAVE + half, ZR + RT)])
    sc.r(x0 - M.EAVE + half + 0.3, ZR + RT, x1 + M.EAVE - half - 0.3, ZR + RT + 0.10, "f", fill=white)
    # downpipes on columns 1,3,5,7
    for x in (M.GRID_X[0], M.GRID_X[2], M.GRID_X[4], M.GRID_X[6]):
        downpipe(sc, x + 0.16, F, ZE + 0.05)
    grid_row(sc, M.GRID_X, [str(k + 1) for k in range(7)])
    levels_left(s, sc, 0.6, [(0.0, "±0.000"), (F, "+0.450 FFL"), (WP, "+3.600"),
                             (ZR + RT, f"+{ZR + RT:.3f} RIDGE")])
    return sc


# ===================================================== NORTH ELEVATION ====
def north(s, ox, oy):
    X = lambda x: M.SITE_W - x            # mirrored: east on the left
    sc = Sec(s, ox, oy, 0.6)
    ground(sc, 0.6, 29.4, M.LV_REAR)
    tree_elev(sc, X(28.95), M.LV_REAR, 6.2, 1.5)
    tree_elev(sc, X(1.05), M.LV_REAR, 6.2, 1.55)
    x0, x1 = X(M.BAR_X1), X(M.BAR_X0)
    sc.r(x0, F, x1, WP, "t", fill=WALL)
    sc.r(x0, M.LV_REAR, x1, F, "t", fill=PLINTH)
    sc.l(x0, 0.30, x1, 0.30, "hair", GREY)
    for i in range(1, M.N_UNITS + 1):
        for op, a, b, m in unit_ops(i, "rear"):
            A_, B_ = X(b), X(a)
            if op.kind == "window":
                window(sc, A_, B_, F + op.sill, F + op.head)
                sc.r(A_ - 0.10, F + op.head + 0.15, B_ + 0.10, F + op.head + 0.25, "t", fill=white)  # hood
                sc.r(A_ - 0.10, F + op.head + 0.10, B_ + 0.10, F + op.head + 0.15, None, fill=SHADE)
            else:
                louvre(sc, A_, B_, F + op.sill, F + op.head)
    # soil vent pipes at the shared wet-core walls (grids 2, 4, 6)
    for g in (M.GRID_X[1], M.GRID_X[3], M.GRID_X[5]):
        h = X(g)
        sc.r(h - 0.05, M.LV_REAR, h + 0.05, ZE + 0.9, "f", fill=white)
        sc.r(h - 0.07, ZE + 0.9, h + 0.07, ZE + 0.98, "f", fill=white)
    # eave shadow band on wall
    sc.r(x0, WP - 0.30, x1, WP, None, fill=rgb("#ececec"))
    sc.r(x0, F, x1, WP, "t")
    fascia(sc, x0 - M.EAVE, x1 + M.EAVE, ZE)
    half = (M.BAR_Y1 + M.EAVE - (M.GRID_Y["A"] - M.COL / 2 - M.EAVE)) / 2
    roof_face(sc, [(x0 - M.EAVE, ZE + RT + 0.02), (x1 + M.EAVE, ZE + RT + 0.02),
                   (x1 + M.EAVE - half, ZR + RT), (x0 - M.EAVE + half, ZR + RT)])
    sc.r(x0 - M.EAVE + half + 0.3, ZR + RT, x1 + M.EAVE - half - 0.3, ZR + RT + 0.10, "f", fill=white)
    for g in (M.GRID_X[0], M.GRID_X[2], M.GRID_X[4], M.GRID_X[6]):
        downpipe(sc, X(g) + (0.25 if g == M.GRID_X[0] else -0.25 if g == M.GRID_X[6] else 0.25),
                 M.LV_REAR, ZE + 0.05)
    grid_row(sc, [X(g) for g in M.GRID_X], [str(k + 1) for k in range(7)])
    levels_left(s, sc, 0.6, [(M.LV_REAR, f"+{M.LV_REAR:.3f}"), (F, "+0.450 FFL"), (WP, "+3.600"),
                             (ZR + RT, f"+{ZR + RT:.3f} RIDGE")])
    return sc, X


# ================================================= EAST / WEST ELEVATIONS ==
def end_elev(s, ox, oy, side):
    """side 'E': h = y (south left);  side 'W': h = 25 - y (north left)."""
    Hf = (lambda y: y) if side == "E" else (lambda y: M.SITE_D - y)
    hA = Hf(M.GRID_Y["A"])
    y_lo, y_hi = 10.6, 23.6
    h_lo, h_hi = sorted((Hf(y_lo), Hf(y_hi)))
    sc = Sec(s, ox, oy, h_lo)
    # ground: courtyard ±0 in front of plinth, side strip +0.150 beside block
    hp = Hf(M.PLINTH_Y0)
    if side == "E":
        ground(sc, h_lo, hp, 0.0); ground(sc, hp, h_hi, M.LV_REAR)
        sc.l(hp, 0.0, hp, M.LV_REAR, "x")
    else:
        ground(sc, h_lo, hp, M.LV_REAR); ground(sc, hp, h_hi, 0.0)
        sc.l(hp, 0.0, hp, M.LV_REAR, "x")
    wy0, wy1 = sorted((Hf(M.BAR_Y0), Hf(M.BAR_Y1)))
    # veranda opening in shade
    va, vb = sorted((Hf(M.GRID_Y["A"] - M.COL / 2), Hf(M.BAR_Y0)))
    sc.r(va, F, vb, WP - M.RING_BEAM, None, fill=SHADE)
    # far veranda columns hidden behind the end one; end wall blank
    sc.r(wy0, F, wy1, WP, "t", fill=WALL)
    sc.r(wy0, WP - 0.30, wy1, WP, None, fill=rgb("#ececec"))
    sc.r(wy0, F, wy1, WP, "t")
    ca, cb = sorted((Hf(M.GRID_Y["A"] - M.COL / 2), Hf(M.GRID_Y["A"] + M.COL / 2)))
    sc.r(ca, F, cb, WP - M.RING_BEAM, "t", fill=WALL)
    sc.r(min(ca, wy0), WP - M.RING_BEAM, max(cb, wy1), WP, "t", fill=WALL)
    pa, pb = sorted((Hf(M.PLINTH_Y0), Hf(M.BAR_Y1)))
    sc.r(pa, M.LV_REAR if side else 0, pb, F, "t", fill=PLINTH)
    if side == "E":
        # ramp seen end-on (bottom landing) + handrails
        ra, rb = sorted((Hf(M.RAMP_Y0), Hf(M.RAMP_Y1)))
        sc.r(ra, 0, rb, F, "t", fill=rgb("#e6e1d8"))
        for hh in (ra + 0.05, rb - 0.05):
            sc.l(hh, 0, hh, F + 0.9, "m")
        sc.r(ra + 0.05, 0.6, rb - 0.05, F + 0.9, "f")
        sc.l(ra + 0.05, 0.9, rb - 0.05, 0.9, "f")
    else:
        # west steps seen end-on
        a = Hf(M.PLINTH_Y0)
        pts = [(a, 0)]
        for k in range(3):
            hk = a + (k + 1) * M.TREAD if False else a + (2 - k) * M.TREAD * (1 if Hf(1) > Hf(0) else -1)
        prof = [(Hf(M.PLINTH_Y0 - M.STEP_PROJ), 0), (Hf(M.PLINTH_Y0 - M.STEP_PROJ), M.RISER),
                (Hf(M.PLINTH_Y0 - M.TREAD), M.RISER), (Hf(M.PLINTH_Y0 - M.TREAD), 2 * M.RISER),
                (Hf(M.PLINTH_Y0), 2 * M.RISER), (Hf(M.PLINTH_Y0), F)]
        sc.v.pline(prof + [(Hf(M.PLINTH_Y0), 0)], "t", closed=True, fill=rgb("#e6e1d8"))
    # roof: hip end triangle
    e0, e1 = sorted((Hf(M.GRID_Y["A"] - M.COL / 2 - M.EAVE), Hf(M.BAR_Y1 + M.EAVE)))
    fascia(sc, e0, e1, ZE)
    roof_face(sc, [(e0, ZE + RT + 0.02), (e1, ZE + RT + 0.02), ((e0 + e1) / 2, ZR + RT)])
    # downpipes at the end column and rear corner
    downpipe(sc, (ca + cb) / 2, F, ZE + 0.05)
    hr = Hf(M.BAR_Y1) + (-0.15 if side == "E" else 0.15)
    downpipe(sc, hr, M.LV_REAR, ZE + 0.05)
    # trees in front: light outlines
    trees = [t for t in M.TREES if (t[0] > 25 if side == "E" else t[0] < 5)
             and h_lo + t[2] < Hf(t[1]) < h_hi - t[2]]
    for (tx, ty, tr) in trees:
        ghost_tree(sc, Hf(ty), M.LV_REAR, 5.6, tr)
    hs = [Hf(M.GRID_Y[k]) for k in ("A", "B", "C")]
    grid_row(sc, hs, ["A", "B", "C"])
    sc.v.dim_chain(sorted(hs), -0.7, "x", size=1.5)
    return sc, h_lo, h_hi


# ================================================= PAVILION ELEVATIONS ==
PWP = M.LV_PAV + 3.150
PZE = PWP - M.EAVE * T
PZR = PWP + (M.PAV_GY[2] + M.COL / 2 - M.PAV_Y0) / 2 * T


def pav_north(s, ox, oy):
    Xf = lambda x: M.SITE_W - x           # viewer in courtyard looking south: east on the left
    sc = Sec(s, ox, oy, Xf(14.2))
    ground(sc, Xf(14.2), Xf(1.2), 0.0)
    x0, x1 = Xf(M.PAV_X1), Xf(M.PAV_X0)
    sc.r(x0, M.LV_PAV, x1, PWP - M.RING_BEAM, None, fill=SHADE)
    for o in M.PAV_OPENINGS:
        ax, line, a0, a1, sill, head, kind, lab = o
        if not (ax == "y" and line == M.PAV_GY[1]):
            continue
        A_, B_ = Xf(a1), Xf(a0)
        z0 = M.LV_PAV + sill
        z1 = M.LV_PAV + head
        if kind == "slide":
            window(sc, A_, B_, z0, z1, glass=rgb("#cdd8df"))
        elif kind in ("door", "door_out"):
            door(sc, A_, B_, z0, z1, fan=False)
        elif kind == "window":
            window(sc, A_, B_, z0, z1, glass=rgb("#cdd8df"))
    for x in M.PAV_GX:
        sc.r(Xf(x) - M.COL / 2, M.LV_PAV, Xf(x) + M.COL / 2, PWP - M.RING_BEAM, "t", fill=WALL)
    sc.r(x0, PWP - M.RING_BEAM, x1, PWP, "t", fill=WALL)
    sc.r(x0, 0, x1, M.LV_PAV, "t", fill=PLINTH)
    fascia(sc, x0 - M.EAVE, x1 + M.EAVE, PZE)
    half = (M.PAV_GY[2] + M.COL / 2 - M.PAV_Y0) / 2 + M.EAVE
    roof_face(sc, [(x0 - M.EAVE, PZE + RT + 0.02), (x1 + M.EAVE, PZE + RT + 0.02),
                   (x1 + M.EAVE - half, PZR + RT), (x0 - M.EAVE + half, PZR + RT)])
    downpipe(sc, Xf(M.PAV_GX[0]) - 0.16, M.LV_PAV, PZE + 0.05)
    sc.text((x0 + x1) / 2, -0.75, "", 1)
    return sc


def pav_south(s, ox, oy):
    sc = Sec(s, ox, oy, 1.2)
    ground(sc, 1.2, 14.2, 0.0)
    x0, x1 = M.PAV_X0, M.PAV_X1
    sc.r(x0, M.LV_PAV, x1, PWP, "t", fill=WALL)
    sc.r(x0, PWP - 0.30, x1, PWP, None, fill=rgb("#ececec"))
    sc.r(x0, M.LV_PAV, x1, PWP, "t")
    for o in M.PAV_OPENINGS:
        ax, line, a0, a1, sill, head, kind, lab = o
        if ax == "y" and line == M.PAV_GY[0]:
            window(sc, a0, a1, M.LV_PAV + sill, M.LV_PAV + head, mull=True)
    sc.r(x0, 0, x1, M.LV_PAV, "t", fill=PLINTH)
    fascia(sc, x0 - M.EAVE, x1 + M.EAVE, PZE)
    half = (M.PAV_GY[2] + M.COL / 2 - M.PAV_Y0) / 2 + M.EAVE
    roof_face(sc, [(x0 - M.EAVE, PZE + RT + 0.02), (x1 + M.EAVE, PZE + RT + 0.02),
                   (x1 + M.EAVE - half, PZR + RT), (x0 - M.EAVE + half, PZR + RT)])
    downpipe(sc, M.PAV_X0 + 0.16, M.LV_PAV, PZE + 0.05)
    for (tx, ty, tr) in [t for t in M.TREES if t[1] < 1.5]:
        ghost_tree(sc, tx, 0.0, 4.0, tr)
    return sc


# ================================================================ SHEETS ==
def sheet_a08(path):
    s = Sheet(path, dict(number="A-08", title="ELEVATIONS — SOUTH + NORTH",
                         subtitle="South: courtyard face behind the shaded veranda. North: rear face, "
                                  "small hooded windows.", scale="1:100"))
    s.frame()
    sc = south(s, 42.0, 178.0)
    view_title(s, 22, 158.5, "SOUTH ELEVATION (courtyard)", None, num=1, size=3.0)
    s.text(31.5, 154.2, "SCALE 1:100", 1.9)
    callouts(s, sc, [
        (8.0, ZR - 0.3, "0.55 long-span aluminium roof, terracotta"),
        (M.BAR_X0 - 0.3, ZE + 0.1, "timber fascia + 150 PVC gutter"),
        (M.GRID_X[2], 2.4, "225 RC columns, painted"),
        (M.GRID_X[1], 1.6, "perforated block screen"),
        (M.to_global(3, 1.5, 0)[0], F + 1.6, "W1 aluminium casement in shade"),
        (M.to_global(4, 3.5, 0)[0], F + 1.2, "D1 hardwood door + louvred fanlight"),
        (M.STEPS[1][0] + 0.9, 0.25, "3 steps"),
        (23.4, 0.7, "1:12 ramp, steel handrails"),
        (M.GRID_X[6] - 0.5, 0.2, "plinth: ceramic tile cladding"),
        (M.GRID_X[4] + 0.16, 2.0, "100 PVC downpipe on column"),
    ], 248.0, width=40)
    sn, X = north(s, 42.0, 60.0)
    view_title(s, 22, 40.5, "NORTH ELEVATION (rear)", None, num=2, size=3.0)
    s.text(31.5, 36.2, "SCALE 1:100", 1.9)
    w2 = M.to_global(5, 1.2, 0)[0]
    callouts(s, sn, [
        (X(w2), F + M.UNIT_OPENINGS[2].head + 0.2, f"{M.HOOD*1000:.0f} RC hood over every bedroom window"),
        (X(M.to_global(5, 3.3, 0)[0]), F + 2.6, "W3 high-level bathroom louvre"),
        (X(M.GRID_X[3]), ZE + 0.5, "soil vent pipe at each shared wet core"),
        (X(M.GRID_X[1]) - 1.2, F + 1.0, "sand-cement render, painted off-white"),
        (X(15.0), ZR - 0.4, "hip roof: same 600 eaves on all sides"),
        (X(M.BAR_X0) - 0.1, M.LV_REAR + 0.15, "plinth 300 above rear strip"),
    ], 128.0, width=44)
    scale_bar(s, 31.5, 15.5, 100, 5, 1, label=False)
    s.text(31.5 + 60, 16.4, "SCALE 1:100", 1.7, "Sans-B")
    notes_block(s, [
        "South face: all glazing sits 2.4 m behind the veranda columns, in shade for most of "
        "the day (see A-01, panel 3).",
        "North face: windows are smaller and hooded; the high bathroom louvres keep privacy "
        "while letting air through.",
        "Finishes: render painted off-white (reflects heat), terracotta roof, hardwood doors, "
        "grey ceramic plinth cladding (washable after rain splash).",
        "Elevations show the residential block only; trees are drawn where they stand beside "
        "the ends of the block.",
    ], title="NOTES")
    s.save()


def sheet_a09(path):
    s = Sheet(path, dict(number="A-09", title="ELEVATIONS — EAST + WEST, PAVILION",
                         subtitle="Blank hipped ends take the low east and west sun.",
                         scale="1:100"))
    s.frame()
    se, lo, hi = end_elev(s, 44.0, 182.0, "E")
    view_title(s, 22, 162.5, "EAST ELEVATION", None, num=1, size=3.0)
    s.text(31.5, 158.2, "SCALE 1:100  ·  looking west (south on the left)", 1.9)
    levels_left(s, se, lo, [(0.0, "±0.000", True), (F, "+0.450 FFL"), (WP, "+3.600"),
                            (ZR + RT, f"+{ZR + RT:.3f} RIDGE")])
    callouts(s, se, [
        (M.GRID_Y["A"], 2.0, "veranda end, column 225"),
        (M.RAMP_Y0 + 0.3, 0.3, "ramp foot + handrails"),
        (18.5, 2.0, "blank 225 end wall, no east glazing"),
        (17.55, ZR - 0.4, "hip end shades the wall"),
        (21.5, 4.0, "trees on boundary (outline)"),
    ], 250.0, width=34, x_min=40, x_max=176)
    sw, lo2, hi2 = end_elev(s, 200.0, 182.0, "W")
    view_title(s, 178, 162.5, "WEST ELEVATION", None, num=2, size=3.0)
    s.text(187.5, 158.2, "SCALE 1:100  ·  looking east (north on the left)", 1.9)
    levels_left(s, sw, lo2, [(0.0, "±0.000", True), (F, "+0.450 FFL"), (WP, "+3.600"),
                             (ZR + RT, f"+{ZR + RT:.3f} RIDGE")])
    callouts(s, sw, [
        (M.SITE_D - M.GRID_Y["A"], 2.0, "veranda end"),
        (M.SITE_D - M.PLINTH_Y0 + 0.3, 0.2, "west steps"),
        (M.SITE_D - 18.5, 2.0, "blank west wall: hottest face"),
        (M.SITE_D - 17.0, 4.2, "shade trees in the west strip"),
    ], 250.0, width=34, x_min=200, x_max=334)
    # pavilion elevations
    pn = pav_north(s, 42.0, 72.0)
    view_title(s, 22, 52.0, "PAVILION — NORTH ELEVATION (courtyard)", None, num=3, size=3.0)
    s.text(31.5, 47.7, "SCALE 1:100", 1.9)
    levels_left(s, pn, M.SITE_W - 14.2, [(0.0, "±0.000", True), (M.LV_PAV, f"+{M.LV_PAV:.3f} FFL"),
                                         (PZR + RT, f"+{PZR + RT:.3f} RIDGE")])
    callouts(s, pn, [
        (M.SITE_W - 5.4, M.LV_PAV + 1.5, "glazed sliding doors 2400"),
        (M.SITE_W - 10.0, M.LV_PAV + 1.0, "laundry door"),
        (M.SITE_W - 11.75, M.LV_PAV + 1.6, "accessible WC (door opens out)"),
        (M.SITE_W - 8.4, M.LV_PAV + 2.0, "canopy columns"),
    ], 112.0, width=40, x_min=40, x_max=176, row_gap=6.5)
    ps = pav_south(s, 200.0, 72.0)
    view_title(s, 178, 52.0, "PAVILION — SOUTH ELEVATION (road)", None, num=4, size=3.0)
    s.text(187.5, 47.7, "SCALE 1:100", 1.9)
    levels_left(s, ps, 1.2, [(0.0, "±0.000", True), (M.LV_PAV, f"+{M.LV_PAV:.3f} FFL"),
                             (PZR + RT, f"+{PZR + RT:.3f} RIDGE")])
    callouts(s, ps, [
        (4.0, M.LV_PAV + 2.0, "high-level windows (noise, privacy)"),
        (2.4, M.LV_PAV + 1.0, "blank west end"),
        (9.6, M.LV_PAV + 2.0, "laundry vent window"),
    ], 112.0, width=34, x_min=200, x_max=334)
    scale_bar(s, 31.5, 15.5, 100, 5, 1, label=False)
    s.text(31.5 + 60, 16.4, "SCALE 1:100", 1.7, "Sans-B")
    notes_block(s, [
        "East and west faces of the block have no windows at all; the hipped roof overhangs "
        "them by 600 and boundary trees shade them in the afternoon.",
        "The veranda is open at both ends, so breezes and people move straight along it.",
        "The pavilion turns a blank face to the west and only high windows to the road; it "
        "opens fully to the courtyard under its own 1.2 m canopy.",
        "Same roof pitch, eaves, fascia, finishes and colours as the residential block.",
    ], title="NOTES")
    s.save()


if __name__ == "__main__":
    sheet_a08("out/A-08_elevations_S_N.pdf")
    sheet_a09("out/A-09_elevations_E_W.pdf")
