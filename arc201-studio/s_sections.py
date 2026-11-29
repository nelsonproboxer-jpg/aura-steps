"""A-07  Sections A-A (site, N-S through Unit 3) and B-B (block, E-W through all units)."""
import math
from shapely.geometry import box, Polygon
import model as M
from cad import (Sheet, View, scale_bar, view_title, notes_block, INK, GREY, LGREY, POCHE,
                 TREE, TREE_D, WIND, white, rgb)

INFO = dict(number="A-07", title="SECTIONS A–A + B–B",
            subtitle="A–A: road to rear boundary through the pavilion and Unit 3. "
                     "B–B: east–west through all six units.",
            scale="1:100")

BLOCK = rgb("#8c8c8c")      # cut blockwork
RC = INK                     # cut reinforced concrete
EARTH = rgb("#b59f80")
HARD = rgb("#e8e2d6")
T = M.TAN
F = M.LV_FFL
WP = M.LV_WALLPLATE
RB = M.RING_BEAM
PAV_WP = M.LV_PAV + 3.150
PAV_CEIL = M.LV_PAV + 3.000


class Sec:
    """Section/elevation view: h horizontal model coordinate, z level."""

    def __init__(self, s, ox, oy, h0, z0=0.0, scale=100):
        self.v = View(s, scale, ox=ox, oy=oy, mx0=h0, my0=z0)
        self.s = s

    def r(self, h0, z0, h1, z1, w="t", fill=None, color=INK, dash=None):
        self.v.rect(min(h0, h1), min(z0, z1), max(h0, h1), max(z0, z1), w, fill, color, dash)

    def l(self, h0, z0, h1, z1, w="t", color=INK, dash=None):
        self.v.line(h0, z0, h1, z1, w, color, dash)

    def poly(self, pts, w="t", fill=None, color=INK, dash=None):
        self.v.pline(pts, w, color, dash, closed=True, fill=fill)

    def text(self, h, z, t, size=1.7, font="Sans", anchor="l", color=INK, rot=0):
        self.v.text(h, z, t, size, font, anchor, color, rot)

    def P(self, h, z):
        return self.v.P(h, z)


# ----------------------------------------------------------- primitives --
def earth(sc, h0, h1, ztop_fn, zbot=-1.25, step=0.05):
    pts = [(h0, zbot)]
    h = h0
    while h <= h1 + 1e-9:
        pts.append((h, ztop_fn(h)))
        h += step
    pts.append((h1, ztop_fn(h1)))
    pts.append((h1, zbot))
    poly = Polygon(pts)
    sc.v.shape(poly, None, fill=rgb("#f4efe6"))
    sc.v.hatch(poly, 45, 1.6, "hair", EARTH)
    # ground line
    gp = [p for p in pts[1:-1]]
    sc.v.pline(gp, "h")


def footing(sc, hc, wall_t=M.T_EXT, ztop=0.30):
    """Strip footing + substructure wall up to underside of slab."""
    w = M.FOUND_W
    sc.r(hc - w / 2, M.FOUND_D, hc + w / 2, M.FOUND_D + M.FOUND_T, "t", fill=RC)
    sc.r(hc - wall_t / 2, M.FOUND_D + M.FOUND_T, hc + wall_t / 2, ztop, "t", fill=BLOCK)


def wall_cut(sc, hc, z0, z1, holes=(), t=M.T_EXT, ring=True, color=BLOCK):
    """Cut wall from z0 to z1 with openings (zs, ze) and RC ring beam at top."""
    a, b = hc - t / 2, hc + t / 2
    zs = [z0]
    for (o0, o1) in holes:
        zs += [o0, o1]
    zs.append(z1 - (RB if ring else 0))
    for k in range(0, len(zs), 2):
        if zs[k + 1] > zs[k]:
            sc.r(a, zs[k], b, zs[k + 1], "t", fill=color)
    for (o0, o1) in holes:
        # window frame in the opening (two thin lines) + lintel is RC
        sc.l(hc - 0.03, o0, hc - 0.03, o1, "f")
        sc.l(hc + 0.03, o0, hc + 0.03, o1, "f")
        sc.r(a, o1, b, o1 + 0.15, "t", fill=RC)          # lintel
    if ring:
        sc.r(a, z1 - RB, b, z1, "t", fill=RC)


def tree_elev(sc, h, z0, height, r, color=TREE_D):
    sc.l(h, z0, h, z0 + height - r * 1.2, 0.35, color)
    n = 28
    pts = []
    import random
    rnd = random.Random(int(h * 10))
    for k in range(n):
        a = 2 * math.pi * k / n
        rr = r * (0.92 + 0.08 * math.sin(k * 2.3) + rnd.uniform(-0.03, 0.03))
        pts.append((h + rr * math.cos(a), z0 + height - r + rr * 0.85 * math.sin(a)))
    sc.v.pline(pts, "f", color, closed=True, fill=rgb("#eef3e8"))


def level(s, X, Y, label, side="l", size=1.75, below=False):
    """Section datum: line + triangle; X is the paper x of the drawing edge."""
    L = 20
    x1 = X - L if side == "l" else X + L
    s.line(min(X, x1), Y, max(X, x1), Y, "hair", GREY)
    tx = X - L + 2.0 if side == "l" else X + L - 2.0
    c = s.c
    c.setFillColor(INK)
    p = c.beginPath()
    p.moveTo(tx, Y); p.lineTo(tx - 1.1, Y + 1.7); p.lineTo(tx + 1.1, Y + 1.7); p.close()
    c.drawPath(p, stroke=0, fill=1)
    if below:
        s.text(tx - 1.1 if side == "l" else tx + 1.1, Y - size - 0.4, label, size, "Sans-B",
               anchor="l" if side == "l" else "r")
    else:
        s.text(tx + (1.8 if side == "l" else -1.8), Y + 0.5, label, size, "Sans-B",
               anchor="l" if side == "l" else "r")


def callout(s, sc, h, z, X, Y, text, size=1.65, width=48, anchor="l"):
    P = sc.P(h, z)
    c = s.c
    c.setFillColor(INK)
    c.circle(P[0], P[1], 0.35, stroke=0, fill=1)
    lines = s.wrap(text, size, width)
    s.line(P[0], P[1], X, Y + 0.6, "f")
    xt = X + (0.8 if anchor == "l" else -0.8)
    yy = Y
    for ln in lines:
        s.text(xt, yy, ln, size, anchor=anchor)
        yy -= size * 1.22


def callouts(s, sc, items, base_y, direction=1, width=44, row_gap=7.6, size=1.6, x_min=20,
             x_max=334):
    """Auto-placed callouts in rows above (direction=+1) or below (-1) a drawing."""
    placed = []
    pts = sorted([(sc.P(h, z), t) for (h, z, t) in items], key=lambda p: p[0][0])
    row_end = {}
    for P, t in pts:
        lines = s.wrap(t, size, width)
        tw = max(s.tw(ln, size) for ln in lines)
        X = min(max(P[0] - 4, x_min), x_max - tw)
        r = 0
        while X < row_end.get(r, -1e9) + 3:
            r += 1
        row_end[r] = X + tw
        lead = size * 1.22
        if direction > 0:
            yb = base_y + r * row_gap
            ytop = yb + (len(lines) - 1) * lead
            anchor = (X + 0.5, yb - 1.0)
        else:
            ytop = base_y - r * row_gap
            anchor = (X + 0.5, ytop + size + 0.6)
        c = s.c
        c.setFillColor(INK)
        c.circle(P[0], P[1], 0.35, stroke=0, fill=1)
        s.line(P[0], P[1], anchor[0], anchor[1], "f")
        s.line(anchor[0], anchor[1], anchor[0] + 3, anchor[1], "f")
        y = ytop
        for ln in lines:
            s.text(X, y, ln, size)
            y -= lead


def truss_elev(sc, ya, yb, ymid, zmid, z0):
    """Fink truss elevation (beyond) between bearing faces ya..yb."""
    w = "xf"
    col = GREY
    sc.l(ya, z0, yb, z0, w, col)
    sc.l(ya, z0, ymid, zmid, w, col); sc.l(ymid, zmid, yb, z0, w, col)
    q1, q3 = ya + (ymid - ya) / 2, ymid + (yb - ymid) / 2
    zq = z0 + (zmid - z0) / 2
    for (a, b) in (((ya + (ymid - ya) * 2 / 3, z0), (q1, zq)), ((ya + (ymid - ya) * 2 / 3, z0), (ymid, zmid)),
                   ((ymid + (yb - ymid) / 3, z0), (q3, zq)), ((ymid + (yb - ymid) / 3, z0), (ymid, zmid))):
        sc.l(a[0], a[1], b[0], b[1], w, col)


# ======================================================= SECTION A-A ====
def section_aa(s, ox, oy):
    h0 = -1.2
    sc = Sec(s, ox, oy, h0)
    W = {op.tag: op for op in M.UNIT_OPENINGS}
    A_, B_, C_ = M.GRID_Y["A"], M.GRID_Y["B"], M.GRID_Y["C"]
    # ---------------- ground profile (existing/proposed)
    def gz(y):
        if y < 0:
            return -0.10
        if y < M.PAV_Y0 - 0.6:
            return 0.0
        if y < M.PAV_Y0:
            return 0.10
        if y < M.PAV_GY[2] + M.COL / 2:
            return M.LV_PAV
        if y < M.PAV_GY[2] + M.COL / 2 + 3.0:
            return M.LV_PAV - (y - (M.PAV_GY[2] + M.COL / 2)) / 20
        if y < M.PLINTH_Y0:
            return 0.0
        if y < M.BAR_Y1:
            return M.LV_FFL
        if y < M.SITE_D - M.BWALL_T:
            return M.LV_REAR
        return 0.40
    earth(sc, h0, M.SITE_D + 0.9, gz)
    # ---------------- background (beyond the cut, looking west) - thin grey
    tree_elev(sc, 11.1, 0.0, 6.4, 2.3)
    tree_elev(sc, 0.85, 0.0, 4.2, 1.05)
    tree_elev(sc, 1.05 - 0.0 + 8.45, 0.0, 6.0, 1.4) if False else None
    # pergola beyond
    px, py, pw, pd = M.PERGOLA
    for yy in (py, py + pd):
        sc.r(yy - 0.075, 0.0, yy + 0.075, 2.70, "xf", color=GREY)
    sc.r(py - 0.3, 2.70, py + pd + 0.3, 2.90, "xf", fill=white, color=GREY)
    sc.text(py + pd / 2, 3.05, "pergola (beyond)", 1.4, anchor="c", color=GREY)
    # west steps beyond
    for k in range(3):
        y_ = M.PLINTH_Y0 - (k + 1) * M.TREAD + M.TREAD
        sc.r(M.PLINTH_Y0 - (3 - k) * M.TREAD + 0.0, 0, M.PLINTH_Y0, (k + 1) * M.RISER, "hair", color=GREY)
    # veranda column + screen beyond (grid 3)
    sc.r(A_ - M.COL / 2, F, A_ + M.COL / 2, WP - RB, "f", color=GREY)
    scr = box(M.BAR_Y0 - 0.9, F, M.BAR_Y0, F + 2.1)
    sc.v.shape(scr, "f", fill=white, color=GREY)
    sc.v.hatch(scr, 45, 0.7, "hair", GREY); sc.v.hatch(scr, -45, 0.7, "hair", GREY)
    # sofa beyond
    sc.r(B_ + 1.25, F, B_ + 2.75, F + 0.80, "xf", color=GREY)
    sc.r(B_ + 1.25, F + 0.42, B_ + 2.75, F + 0.80, "hair", color=GREY)
    # pavilion roof beyond (full hip profile up to the ridge)
    pr0, pr1 = M.PAV_Y0 - M.EAVE, M.PAV_GY[2] + M.COL / 2 + M.EAVE
    pym = (M.PAV_Y0 + M.PAV_GY[2] + M.COL / 2) / 2
    pzr = PAV_WP + (pym - M.PAV_Y0) * T
    pze = PAV_WP - M.EAVE * T
    sc.v.pline([(pr0, pze + M.ROOF_T), (pym, pzr + M.ROOF_T), (pr1, pze + M.ROOF_T)], "f", GREY)
    # bar truss beyond
    ya, yb = A_ - M.COL / 2, M.BAR_Y1
    ym = (ya + yb) / 2
    zr = WP + (ym - ya) * T
    truss_elev(sc, ya, yb, ym, zr, WP)
    # ---------------- front boundary + verge
    footing(sc, M.BWALL_T / 2, ztop=-0.10)
    sc.r(0, -0.10, M.BWALL_T, M.FRONT_H, "t", fill=BLOCK)
    for k in range(0, 7):
        hh = M.FRONT_H + k * 0.15
    sc.l(M.BWALL_T / 2, M.FRONT_H, M.BWALL_T / 2, 1.80, "m")
    sc.l(-0.05, 1.80, M.BWALL_T + 0.05, 1.80, "m")
    # ---------------- pavilion cut at x = 12.0 (store + accessible WC bay)
    gy = M.PAV_GY
    h = M.T_EXT / 2
    slab_t = M.SLAB_T
    sc.r(M.PAV_Y0, M.LV_PAV - slab_t, gy[2] + M.COL / 2, M.LV_PAV, "t", fill=RC)
    sc.r(M.PAV_Y0, -0.30, gy[2] + M.COL / 2, M.LV_PAV - slab_t, None, fill=HARD)
    for yc in (gy[0], gy[1]):
        footing(sc, yc, ztop=M.LV_PAV - slab_t)
    footing(sc, gy[2], wall_t=M.COL, ztop=M.LV_PAV - slab_t)
    wall_cut(sc, gy[0], M.LV_PAV, PAV_WP)                                  # south wall (solid)
    wall_cut(sc, gy[1], M.LV_PAV + 2.1, PAV_WP)                           # WC door below lintel
    sc.r(gy[1] - h, M.LV_PAV + 2.1, gy[1] + h, M.LV_PAV + 2.25, "t", fill=RC)
    sc.l(gy[1], M.LV_PAV, gy[1], M.LV_PAV + 2.1, "hair", GREY, dash=[1, 0.6])
    # WC/store partition to ceiling
    sp = M.PAV_WC_SPLIT
    sc.r(sp - M.T_INT, M.LV_PAV, sp, PAV_CEIL, "t", fill=BLOCK)
    # ceiling
    sc.l(gy[0] + h, PAV_CEIL, gy[1] - h, PAV_CEIL, "t")
    # canopy beam (cut) + column beyond
    sc.r(gy[2] - M.COL / 2, PAV_WP - RB, gy[2] + M.COL / 2, PAV_WP, "t", fill=RC)
    sc.r(gy[2] - M.COL / 2, M.LV_PAV, gy[2] + M.COL / 2, PAV_WP - RB, "f", color=GREY)
    # pavilion roof cut at x = 12.0 (east hip zone)
    zc = PAV_WP + (M.PAV_X1 - M.SEC_A_X) * T
    ys0 = M.PAV_Y0 + (zc - PAV_WP) / T
    ys1 = gy[2] + M.COL / 2 - (zc - PAV_WP) / T
    under = [(pr0, pze), (ys0, zc), (ys1, zc), (pr1, pze)]
    top = [(a, b + M.ROOF_T) for a, b in under]
    sc.poly(under + top[::-1], "t", fill=rgb("#cfcfcf"))
    sc.v.pline(top, "h")
    for yy in (pr0, pr1):
        sc.r(yy - 0.03 if yy < 5 else yy, pze - 0.05, yy + 0.03 if yy < 5 else yy + 0.03,
             pze + M.ROOF_T + 0.02, "t", fill=white)
    sc.text((M.PAV_Y0 + sp) / 2, M.LV_PAV + 1.3, "STORE", 1.5, "Sans-B", anchor="c")
    sc.text((sp + gy[1]) / 2, M.LV_PAV + 1.3, "ACC. WC", 1.5, "Sans-B", anchor="c")
    sc.text((gy[1] + gy[2]) / 2 + 0.1, M.LV_PAV + 2.4, "CANOPY", 1.4, "Sans-B", anchor="c")
    sc.text(9.6, 0.25, "COURTYARD", 1.7, "Sans-B", anchor="c")
    # ---------------- residential block cut at x = 12.0 (Unit 3)
    slab_top = F
    sc.r(M.PLINTH_Y0, F - M.SLAB_T, M.BAR_Y1, F, "t", fill=RC)
    sc.r(M.PLINTH_Y0, -0.35, M.BAR_Y1, F - M.SLAB_T, None, fill=HARD)
    sc.v.stipple(box(M.PLINTH_Y0, -0.35, M.BAR_Y1, F - M.SLAB_T), 1.2, 0.07, GREY, seed=2)
    for yc in (M.PLINTH_Y0 + h, B_, C_):
        footing(sc, yc, ztop=F - M.SLAB_T)
    # veranda edge beam (cut, runs E-W)
    sc.r(A_ - M.COL / 2, WP - RB, A_ + M.COL / 2, WP, "t", fill=RC)
    # front wall through W1, rear wall through W2
    wall_cut(sc, B_, F, WP, [(F + W["W1"].sill, F + W["W1"].head)])
    wall_cut(sc, C_, F, WP, [(F + W["W2"].sill, F + W["W2"].head)])
    sc.r(M.BAR_Y1, F + W["W2"].head + 0.15, M.BAR_Y1 + M.HOOD, F + W["W2"].head + 0.25, "t", fill=RC)
    # ceiling
    sc.l(B_ + h, M.LV_CEIL, C_ - h, M.LV_CEIL, "t")
    # cut furniture: desk, storage divider, bed
    sc.r(B_ + h, F + 0.70, B_ + h + 0.55, F + 0.75, "f", fill=white)
    sc.l(B_ + h + 0.5, F, B_ + h + 0.5, F + 0.70, "f")
    sh0, sh1 = B_ + 3.7125, B_ + 4.6125
    sc.r(sh0, F, sh1, F + 2.40, "f", fill=white)
    sc.l(sh0 + 0.3, F, sh0 + 0.3, F + 2.40, "hair")
    for k in range(1, 5):
        sc.l(sh0, F + k * 0.45, sh0 + 0.3, F + k * 0.45, "hair")
    sc.r(B_ + 5.4375, F, C_ - h, F + 0.30, "f", fill=white)
    sc.r(B_ + 5.4375, F + 0.30, C_ - h, F + 0.52, "f", fill=rgb("#f1f1f1"))
    sc.r(C_ - h - 0.05, F, C_ - h, F + 1.0, "f", fill=white)
    # roof cut (full profile: x = 12 lies between the hips)
    re0, re1 = ya - M.EAVE, yb + M.EAVE
    ze = WP - M.EAVE * T
    under = [(re0, ze), (ym, zr), (re1, ze)]
    top = [(a, b + M.ROOF_T) for a, b in under]
    sc.poly(under + top[::-1], "t", fill=rgb("#cfcfcf"))
    sc.v.pline(top, "h")
    for yy in (re0, re1):
        sc.r(yy - 0.03, ze - 0.05, yy + 0.03, ze + M.ROOF_T + 0.02, "t", fill=white)
    # ridge vent
    sc.r(ym - 0.15, zr + M.ROOF_T, ym + 0.15, zr + M.ROOF_T + 0.12, "t", fill=white)
    # labels in rooms
    sc.text(B_ + 1.9, F + 1.8, "LIVING / STUDY", 1.7, "Sans-B", anchor="c")
    sc.text(B_ + 6.4, F + 1.8, "SLEEPING", 1.7, "Sans-B", anchor="c")
    sc.text(A_ + 1.2, F + 2.6, "VERANDA", 1.6, "Sans-B", anchor="c")
    sc.text(M.BAR_Y1 + 1.0, M.LV_REAR + 0.25, "rear strip", 1.4, anchor="c", color=GREY)
    # ---------------- rear boundary wall
    footing(sc, M.SITE_D - M.BWALL_T / 2, ztop=M.LV_REAR)
    sc.r(M.SITE_D - M.BWALL_T, M.LV_REAR, M.SITE_D, M.LV_REAR + M.BWALL_H, "t", fill=BLOCK)
    sc.r(M.SITE_D - M.BWALL_T - 0.03, M.LV_REAR + M.BWALL_H, M.SITE_D + 0.03,
         M.LV_REAR + M.BWALL_H + 0.08, "t", fill=RC)
    sc.text(M.SITE_D + 0.35, 0.55, "neighbour", 1.3, color=GREY)
    # ---------------- dims + levels
    X_left = sc.P(h0, 0)[0]
    X_right = sc.P(M.SITE_D + 0.9, 0)[0]
    for z, lab in ((0.0, "±0.000 COURTYARD"), (F, "+0.450 FFL"),
                   (WP, "+3.600 WALL PLATE"), (zr + M.ROOF_T, f"+{zr + M.ROOF_T:.3f} RIDGE")):
        level(s, X_left, sc.P(0, z)[1], lab)
    level(s, X_left, sc.P(0, M.LV_CEIL)[1], "+3.450 CEILING", below=True)
    for z, lab in ((M.LV_REAR, f"+{M.LV_REAR:.3f} REAR"), (M.FOUND_D, f"{M.FOUND_D:.3f} FOOTING"),
                   (M.LV_REAR + M.BWALL_H + 0.08, f"+{M.LV_REAR + M.BWALL_H + 0.08:.3f} WALL")):
        level(s, X_right, sc.P(0, z)[1], lab, side="r")
    sc.v.dim_chain([F, F + W["W1"].sill, F + W["W1"].head, M.LV_CEIL], B_ - 0.7, "y", size=1.55)
    sc.v.dim_chain([F, M.LV_CEIL], C_ + 1.15, "y", size=1.55, side=-1)
    sc.v.dim_chain([0, gy[0], gy[1], gy[2]], -1.0, "x", size=1.5, labels=None) if False else None
    # grid bubbles under section
    zb = -1.85
    for yv, lab in ((A_, "A"), (B_, "B"), (C_, "C")):
        sc.l(yv, zb + 0.32, yv, M.FOUND_D, "xf", GREY, dash=[6, 1.2, 1, 1.2])
        sc.v.grid_bubble(yv, zb, lab, r_mm=2.6, size=2.2)
    sc.v.dim_chain([A_, B_, C_], zb + 0.55, "x", size=1.5)
    return sc, ym, zr


# ======================================================= SECTION B-B ====
def section_bb(s, ox, oy):
    h0 = 0.6
    h1 = M.SITE_W - 0.6
    sc = Sec(s, ox, oy, h0)
    yb = M.SEC_B_Y
    h = M.T_EXT / 2

    def gz(x):
        if M.BAR_X0 <= x <= M.BAR_X1:
            return F
        return M.LV_REAR
    earth(sc, h0, h1, gz)
    # trees beyond (west + east, y = 20.8 > 20.6)
    tree_elev(sc, 1.05, M.LV_REAR, 6.2, 1.55)
    tree_elev(sc, 28.95, M.LV_REAR, 6.2, 1.5)
    # roof geometry at y = 20.6
    zu = WP + (M.BAR_Y1 - yb) * T              # underside where the N plane is cut
    ze = WP - M.EAVE * T
    xa, xb = M.BAR_X0 - M.EAVE, M.BAR_X1 + M.EAVE
    xw = M.BAR_X0 + (zu - WP) / T               # where W hip meets the N plane
    xe = M.BAR_X1 - (zu - WP) / T
    # slab + hardcore + footings
    sc.r(M.BAR_X0, F - M.SLAB_T, M.BAR_X1, F, "t", fill=RC)
    sc.r(M.BAR_X0, -0.35, M.BAR_X1, F - M.SLAB_T, None, fill=HARD)
    sc.v.stipple(box(M.BAR_X0, -0.35, M.BAR_X1, F - M.SLAB_T), 1.2, 0.07, GREY, seed=5)
    for x in M.GRID_X:
        footing(sc, x, ztop=F - M.SLAB_T)
    # ---- background (looking north): rear wall interior, windows, fittings
    for i in range(1, M.N_UNITS + 1):
        sp = M.unit_spec(i)
        for op in M.unit_openings(i):
            if op.wall != "rear":
                continue
            xa_, _ = M.to_global(i, op.u0, 0); xb_, _ = M.to_global(i, op.u1, 0)
            x0_, x1_ = min(xa_, xb_), max(xa_, xb_)
            sc.r(x0_, F + op.sill, x1_, F + op.head, "f", fill=rgb("#eef3f6"), color=GREY)
            if op.kind == "window":
                sc.l((x0_ + x1_) / 2, F + op.sill, (x0_ + x1_) / 2, F + op.head, "hair", GREY)
            else:
                for k in range(1, 6):
                    zz = F + op.sill + k * (op.head - op.sill) / 6
                    sc.l(x0_, zz, x1_, zz, "hair", GREY)
        # shower screen beyond
        a_, _ = M.to_global(i, M.BATH_U0, 0); b_, _ = M.to_global(i, M.BATH_U0 + 0.9, 0)
        sc.r(min(a_, b_), F, max(a_, b_), F + 2.0, "hair", color=GREY, dash=[1.0, 0.6])
        # WC beyond (side view against the party wall)
        wu, wv = sp.wc
        if wv > yb - M.GRID_Y["B"]:
            xw_, _ = M.to_global(i, wu, 0)
            d = -1 if not M.unit_origin(i)[2] else 1
            sc.r(xw_, F + 0.40, xw_ + d * 0.60, F + 0.42, "f", color=GREY)
            sc.r(xw_, F, xw_ + d * 0.45, F + 0.40, "f", color=GREY)
            sc.r(xw_, F + 0.42, xw_ + d * 0.18, F + 0.95, "f", color=GREY)
        # nightstand beyond
        nu = M.IL + sp.bed_w + 0.05
        a_, _ = M.to_global(i, nu, 0); b_, _ = M.to_global(i, nu + 0.4, 0)
        sc.r(min(a_, b_), F, max(a_, b_), F + 0.55, "hair", color=GREY)
    # ---- cut elements
    for k, x in enumerate(M.GRID_X):
        end = k in (0, len(M.GRID_X) - 1)
        if end:
            wall_cut(sc, x, F, WP)
        else:
            # party wall rises to underside of roof (fire separation)
            wall_cut(sc, x, F, WP)
            sc.r(x - h, WP, x + h, zu - 0.02, "t", fill=BLOCK)
    for i in range(1, M.N_UNITS + 1):
        sp = M.unit_spec(i)
        # bath partition (150) up to the bath ceiling, then storage-deck lip
        a_, _ = M.to_global(i, M.PART_U[0], 0); b_, _ = M.to_global(i, M.PART_U[1], 0)
        p0, p1 = min(a_, b_), max(a_, b_)
        zbc = F + M.BATH_CEIL
        sc.r(p0, F, p1, zbc + 0.10, "t", fill=BLOCK)
        # bathroom ceiling + storage deck (between partition and party wall)
        xw_, _ = M.to_global(i, M.IR, 0)
        d0, d1 = (p1, xw_) if xw_ > p1 else (xw_, p0)
        sc.r(d0, zbc - 0.0, d1, zbc + 0.04, "t", fill=white)
        sc.r(d0 + 0.15, zbc + 0.04, d0 + 0.65, zbc + 0.40, "hair", color=GREY)
        sc.r(d1 - 0.70, zbc + 0.04, d1 - 0.15, zbc + 0.32, "hair", color=GREY)
        # main ceiling
        x0u, _ = M.to_global(i, M.IL, 0); x1u, _ = M.to_global(i, M.IR, 0)
        sc.l(min(x0u, x1u), M.LV_CEIL, max(x0u, x1u), M.LV_CEIL, "t")
        # bed cut (y=20.6 crosses the bed)
        a_, _ = M.to_global(i, M.IL, 0); b_, _ = M.to_global(i, M.IL + sp.bed_w, 0)
        sc.r(min(a_, b_), F, max(a_, b_), F + 0.30, "f", fill=white)
        sc.r(min(a_, b_), F + 0.30, max(a_, b_), F + 0.52, "f", fill=rgb("#f1f1f1"))
        # basin cut where y=20.6 crosses it
        bu, bv = sp.basin
        if abs((bv + M.GRID_Y["B"]) - yb) < 0.25:
            a_, _ = M.to_global(i, bu, 0); b_, _ = M.to_global(i, bu + 0.42, 0)
            sc.r(min(a_, b_), F + 0.70, max(a_, b_), F + 0.85, "f", fill=white)
        # labels
        xm, _ = M.to_global(i, 1.15, 0)
        sc.text(xm, F + 1.0, "SLEEP", 1.4, "Sans-B", anchor="c")
        xbm, _ = M.to_global(i, (M.BATH_U0 + M.IR) / 2, 0)
        sc.text(xbm, F + 1.0, "BATH", 1.4, "Sans-B", anchor="c")
        sc.text((min(x0u, x1u) + max(x0u, x1u)) / 2, F + 3.05 + 0.0 if False else M.LV_CEIL - 0.35,
                f"STUDIO {i}", 1.5, "Sans-B", anchor="c", color=GREY)
    # roof cut at y = 20.6 + truss chords cut
    under = [(xa, ze), (xw, zu), (xe, zu), (xb, ze)]
    top = [(a, b + M.ROOF_T) for a, b in under]
    sc.poly(under + top[::-1], "t", fill=rgb("#cfcfcf"))
    sc.v.pline(top, "h")
    for xx in (xa, xb):
        sc.r(xx - 0.03, ze - 0.05, xx + 0.03, ze + M.ROOF_T + 0.02, "t", fill=white)
    # eave/fascia beyond (rear eave lower)
    sc.l(xa, ze, xb, ze, "f", GREY)
    for gx in M.GRID_X[:-1]:
        for k in range(4):
            x = gx + 0.525 + k * 1.05
            sc.r(x - 0.025, zu - 0.15, x + 0.025, zu, "hair", fill=INK)
            sc.r(x - 0.025, WP, x + 0.025, WP + 0.15, "hair", fill=INK)
            sc.l(x, WP + 0.15, x, zu - 0.15, "hair", GREY)
    # ---- grids, levels, dims
    zb = -1.85
    for k, x in enumerate(M.GRID_X):
        sc.l(x, zb + 0.32, x, M.FOUND_D, "xf", GREY, dash=[6, 1.2, 1, 1.2])
        sc.v.grid_bubble(x, zb, str(k + 1), r_mm=2.6, size=2.2)
    sc.v.dim_chain(M.GRID_X, zb + 0.55, "x", size=1.5)
    X_left = sc.P(h0, 0)[0]
    for z, lab in ((M.LV_REAR, f"+{M.LV_REAR:.3f} GROUND"), (F, "+0.450 FFL"),
                   (F + M.BATH_CEIL, f"+{F + M.BATH_CEIL:.3f} BATH CEILING"),
                   (WP, "+3.600 WALL PLATE"),
                   (zu + M.ROOF_T, f"+{zu + M.ROOF_T:.3f} ROOF AT CUT")):
        level(s, X_left, sc.P(0, z)[1], lab)
    level(s, X_left, sc.P(0, M.LV_CEIL)[1], "+3.450 CEILING", below=True)
    sc.v.dim_chain([F, F + M.BATH_CEIL, M.LV_CEIL], M.GRID_X[-1] + 0.45, "y", size=1.55, side=-1)
    return sc, zu


def build(path):
    s = Sheet(path, INFO)
    s.frame()
    # ----------------------------------------------- A-A
    sa, ym, zr = section_aa(s, 42.0, 190.0)
    view_title(s, 22, 168.5, "SECTION A–A", None, num=1, size=3.0)
    s.text(31.5, 164.2, "SCALE 1:100  ·  through pavilion WC/store bay, courtyard and Unit 3 — looking west",
           1.9)
    W = {op.tag: op for op in M.UNIT_OPENINGS}
    B_, C_ = M.GRID_Y["B"], M.GRID_Y["C"]
    A_ = M.GRID_Y["A"]
    ze = M.LV_WALLPLATE - M.EAVE * M.TAN
    callouts(s, sa, [
        (0.1, 1.5, "0.9 m front wall + railing"),
        (M.PAV_GY[1] - 1.2, M.LV_PAV + 3.15, "pavilion ceiling +3.150; hipped roof"),
        (M.PAV_WC_SPLIT - 0.07, M.LV_PAV + 2.0, "150 block partition"),
        (A_ - M.COL / 2 - M.EAVE, ze + 0.1, "600 eaves, fascia, 150 PVC gutter"),
        (A_, M.LV_WALLPLATE - 0.1, "225 RC veranda beam"),
        (B_, M.LV_FFL + W["W1"].sill + 0.6, "W1: sill +1.350, head +2.550"),
        (ym - 1.6, zr - 0.5, "0.55 aluminium sheet, purlins, foil, Fink trusses 1200 c/c, ridge vent"),
        (B_ + 4.1, M.LV_FFL + 1.9, "storage divider"),
        (C_ - 2.5, M.LV_CEIL, "PVC ceiling +3.450"),
        (C_ + 0.4, M.LV_FFL + W["W2"].head + 0.2, f"{M.HOOD*1000:.0f} RC hood over W2"),
        (M.SITE_D - 0.1, M.LV_REAR + 1.6, "2.1 m boundary wall"),
    ], 260.0)
    # ----------------------------------------------- B-B
    sb, zu = section_bb(s, 45.0, 63.0)
    view_title(s, 22, 36.0, "SECTION B–B", None, num=2, size=3.0)
    s.text(31.5, 31.7, "SCALE 1:100  ·  east–west through bathrooms and sleeping zones of all six units — "
                       "looking north", 1.9)
    xs, _ = M.to_global(1, (M.BATH_U0 + M.IR) / 2, 0)
    callouts(s, sb, [
        (M.GRID_X[1], zu - 0.3, "225 party wall up to the roof sheet: fire + sound separation"),
        (xs, M.LV_FFL + M.BATH_CEIL + 0.2, "storage deck over bathroom (bath ceiling +2.850)"),
        (M.GRID_X[2] + 0.53, zu - 0.08, "truss rafters + ceiling ties, cut"),
        (M.GRID_X[3], M.LV_WALLPLATE - 0.1, "225 RC ring beam ties walls + columns"),
        (M.BAR_X1 - 0.11, M.LV_FFL + 1.4, "blank east end wall"),
    ], 133.0, width=46)
    callouts(s, sb, [
        (M.GRID_X[4] + 0.25, -0.8, "675 x 225 strip footing at -0.900 under every wall"),
        (M.GRID_X[5] - 1.4, M.LV_FFL - 0.08, "150 RC slab + DPM on compacted hardcore"),
    ], 30.0, direction=-1, width=60, x_min=130, row_gap=6.5)
    scale_bar(s, 31.5, 15.5, 100, 5, 1, label=False)
    s.text(31.5 + 60, 16.4, "SCALE 1:100", 1.7, "Sans-B")
    notes_block(s, [
        "Walk-up plinth: FFL +0.450, three 150 risers above the courtyard; keeps floors dry in "
        "the wet season and lifts sills above splash and dust.",
        "Units are 3.0 m floor-to-ceiling; the 25° roof space above is ventilated by eaves vents "
        "and a ridge vent, so roof heat is not trapped over the ceiling.",
        "Load path: aluminium sheet → purlins → Fink trusses → RC ring beam → RC columns and "
        "block walls → strip footings at -0.900.",
        "Party walls rise to the roof (B–B): each unit is a separate fire and sound compartment.",
        "Bathrooms have a lower ceiling (+2.850); the space above is a storage deck — the "
        "brief's extra storage, without using floor area.",
        "Ground levels are assumed (no survey): courtyard ±0.000, rear strip +0.150, "
        "pavilion +0.150.",
    ], title="NOTES")
    s.save()


if __name__ == "__main__":
    build("out/A-07_sections.pdf")
