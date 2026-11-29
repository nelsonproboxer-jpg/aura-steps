"""Export a 3D scene (JSON) from model.py for the perspective renderer.

Coordinates in the JSON are model metres: x east, y north, z up.
The renderer maps them to three.js (X = x, Y = z, Z = -y).
"""
import json, math, random
from shapely.geometry import box, Polygon, MultiPolygon
from shapely.ops import unary_union
import model as M
import geom as G
import geom_site as GS
import solar as SO

F, WP = M.LV_FFL, M.LV_WALLPLATE
h = M.T_EXT / 2
OUT = []


def add(kind, mat, **kw):
    kw.update(kind=kind, mat=mat)
    OUT.append(kw)


def bx(x0, y0, z0, x1, y1, z1, mat):
    add("box", mat, min=[min(x0, x1), min(y0, y1), min(z0, z1)],
        max=[max(x0, x1), max(y0, y1), max(z0, z1)])


def ext(geom, z0, z1, mat):
    gs = [geom] if isinstance(geom, Polygon) else list(getattr(geom, "geoms", []))
    for g in gs:
        if g.is_empty or g.area < 1e-6:
            continue
        g = g.buffer(0)
        add("ext", mat, shape=[list(p) for p in g.exterior.coords][:-1],
            holes=[[list(p) for p in r.coords][:-1] for r in g.interiors], z0=z0, z1=z1)


def poly3(pts, mat, double=True):
    add("poly", mat, pts=[list(p) for p in pts], double=double)


def cyl(x, y, z0, z1, r, mat, seg=20):
    add("cyl", mat, c=[x, y], z0=z0, z1=z1, r=r, seg=seg)


def sph(x, y, z, r, mat, sy=1.0):
    add("sph", mat, c=[x, y, z], r=r, sy=sy)


def rbox(cx, cy, cz, sx, sy, sz, rot, mat):
    """box centred at (cx,cy,cz), sizes along local x,y,z, rotated about z (deg)."""
    add("rbox", mat, c=[cx, cy, cz], s=[sx, sy, sz], rot=rot)


def U(i, u, v):
    return M.to_global(i, u, v)


def ubx(i, u0, v0, z0, u1, v1, z1, mat):
    a = U(i, u0, v0); b = U(i, u1, v1)
    bx(a[0], a[1], z0, b[0], b[1], z1, mat)


# ============================================================== BLOCK ======
def block():
    gx, B, C = M.GRID_X, M.GRID_Y["B"], M.GRID_Y["C"]
    full = [box(M.BAR_X0, B - h, M.BAR_X1, B + h), box(M.BAR_X0, C - h, M.BAR_X1, C + h)]
    for x in gx:
        full.append(box(x - h, B - h, x + h, C + h))
    full = unary_union(full)
    ops = []
    for i in range(1, M.N_UNITS + 1):
        for op in M.unit_openings(i):
            if op.wall in ("front", "rear"):
                ops.append((G.opening_box(i, op), op, i))
    holes = unary_union([o[0] for o in ops])
    ext(full.difference(holes), F, WP, "plaster")
    for g, op, i in ops:
        if op.sill > 0:
            ext(g, F, F + op.sill, "plaster")
        top = F + op.head + (0.30 if op.kind == "door" else 0.0)
        ext(g, top, WP, "plaster")
        windows(g, op, i)
    # partitions (to bath ceiling + lip), door D2 lintel
    for i in range(1, M.N_UNITS + 1):
        sp = M.unit_spec(i)
        pv = sp.part_v
        part = unary_union([G.ubox(i, M.PART_U[0], pv[0], M.PART_U[1], M.IB),
                            G.ubox(i, M.PART_U[0], pv[0], M.IR, pv[1])]).difference(full)
        d2 = [op for op in M.unit_openings(i) if op.tag == "D2"][0]
        db = G.opening_box(i, d2)
        ext(part.difference(db), F, F + M.BATH_CEIL + 0.10, "plaster")
        ext(db, F + 2.10, F + M.BATH_CEIL + 0.10, "plaster")
        # bath ceiling / storage deck
        bth = G.ubox(i, M.BATH_U0, sp.bath_v0, M.IR, M.IB)
        ext(bth, F + M.BATH_CEIL, F + M.BATH_CEIL + 0.04, "ceiling")
        # sliding door panel parked beside opening (closed for privacy)
        x0, y0, x1, y1 = db.bounds
        bx(x0, y0 - 0.06, F, x1, y0 - 0.02, F + 2.10, "door_white")
        # unit floor + ceiling
        fl = G.ubox(i, M.IL, M.IF, M.IR, M.IB)
        ext(fl, F - 0.01, F, "floor_tile")
        ext(fl, M.LV_CEIL, M.LV_CEIL + 0.03, "ceiling")
    # plinth + veranda
    bx(M.BAR_X0, M.PLINTH_Y0, 0.0, M.BAR_X1, M.BAR_Y1, F - 0.012, "plinth")
    bx(M.BAR_X0, M.PLINTH_Y0, F - 0.012, M.BAR_X1, M.BAR_Y0, F, "paving_v")
    # columns + veranda beam
    A = M.GRID_Y["A"]
    for x in gx:
        bx(x - M.COL / 2, A - M.COL / 2, F, x + M.COL / 2, A + M.COL / 2, WP - M.RING_BEAM, "plaster")
    bx(M.BAR_X0, A - M.COL / 2, WP - M.RING_BEAM, M.BAR_X1, A + M.COL / 2, WP, "plaster")
    # perforated screens
    for x in gx[1:-1]:
        bx(x - 0.075, M.BAR_Y0 - 0.9, F, x + 0.075, M.BAR_Y0, F + 2.1, "screen")
    # steps + ramp
    for x0, x1 in M.STEPS:
        for k in range(3):
            bx(x0, M.PLINTH_Y0 - M.STEP_PROJ + k * M.TREAD, 0, x1, M.PLINTH_Y0, (k + 1) * M.RISER, "plinth")
    t0, t1 = M.RAMP_TOP_LANDING
    r0, r1 = M.RAMP_RUN
    y0, y1 = M.RAMP_Y0, M.RAMP_Y1
    bx(t0, y0, 0, t1, y1, F, "plinth")
    poly3([(t1, y0, F), (r1, y0, 0.01), (r1, y1, 0.01), (t1, y1, F)], "paving_v")
    poly3([(t1, y0, 0), (t1, y0, F), (r1, y0, 0.01)], "plinth")
    for yy in (y0 + 0.05, y1 - 0.05):
        for k in range(8):
            xx = t0 + 0.1 + k * (M.RAMP_BOT_LANDING[1] - 0.2 - t0) / 7
            zb = F if xx <= t1 else (max(0.0, F - (xx - t1) / 12) if xx <= r1 else 0.0)
            cyl(xx, yy, zb, zb + 0.9, 0.022, "steel")
    roof_hip(*M.roof_bar(), M.LV_WALLPLATE, spring=(M.BAR_X0, M.GRID_Y["A"] - M.COL / 2, M.BAR_X1, M.BAR_Y1))


def windows(g, op, i):
    x0, y0, x1, y1 = g.bounds
    yc = (y0 + y1) / 2
    z0, z1 = F + op.sill, F + op.head
    fw, ft = 0.05, 0.07
    if op.kind == "door":
        # D1 open ~85 deg inward, hinged on the right jamb (standard hand)
        m = M.unit_origin(i)[2]
        hx = x1 if not m else x0
        w = x1 - x0
        sgn = -1 if not m else 1
        rbox(hx + sgn * 0.03, yc + h + w / 2 + 0.02, F + 1.05, 0.04, w, 2.10, 0, "wood_door")
        # fanlight louvres
        for k in range(5):
            bx(x0, yc - 0.03, z1 + 0.03 + k * 0.055, x1, yc + 0.03, z1 + 0.06 + k * 0.055, "frame")
        bx(x0, yc - 0.04, F, x0 + 0.04, yc + 0.04, z1 + 0.3, "frame")
        bx(x1 - 0.04, yc - 0.04, F, x1, yc + 0.04, z1 + 0.3, "frame")
        return
    if op.kind == "louvre":
        for k in range(6):
            zz = z0 + 0.05 + k * (z1 - z0 - 0.1) / 5
            rbox((x0 + x1) / 2, yc, zz, x1 - x0, 0.09, 0.008, 0, "glass_obs")
        for xx in (x0, x1 - fw):
            bx(xx, yc - ft / 2, z0, xx + fw, yc + ft / 2, z1, "frame")
        return
    # casement window: frame, mullion, glass, sill
    for (a, b, c_, d) in ((x0, z0, x1, z0 + fw), (x0, z1 - fw, x1, z1), (x0, z0, x0 + fw, z1),
                          (x1 - fw, z0, x1, z1), ((x0 + x1) / 2 - 0.025, z0, (x0 + x1) / 2 + 0.025, z1)):
        bx(a, yc - ft / 2, b, c_, yc + ft / 2, d, "frame")
    bx(x0 + fw, yc - 0.005, z0 + fw, x1 - fw, yc + 0.005, z1 - fw, "glass")
    out = -1 if op.wall == "front" else 1
    yo = (y0 if out < 0 else y1)
    bx(x0 - 0.05, yo, z0 - 0.04, x1 + 0.05, yo + out * 0.06, z0, "concrete")
    if op.wall == "rear":
        bx(x0 - 0.1, yo, z1 + 0.15, x1 + 0.1, yo + M.HOOD, z1 + 0.25, "concrete")


def roof_hip(x0, y0, x1, y1, zwp, spring, t=M.ROOF_T, fascia=True):
    """Hipped roof; planes spring from wall-plate level at the support faces."""
    sx0, sy0, sx1, sy1 = spring
    T = M.TAN
    zof = lambda d: zwp + d * T
    half = (y1 - y0) / 2
    ym = (y0 + y1) / 2
    ze = zwp - (sy0 - y0) * T
    zr = zof(ym - sy0)
    if x1 - x0 > y1 - y0:
        r0, r1 = (x0 + half, ym), (x1 - half, ym)
    else:
        r0 = r1 = ((x0 + x1) / 2, ym)
    planes = [[(x0, y0), (x1, y0), r1, r0], [(x1, y1), (x0, y1), r0, r1],
              [(x0, y1), (x0, y0), r0], [(x1, y0), (x1, y1), r1]]
    for pl in planes:
        under = [(p[0], p[1], ze if p in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)) else zr) for p in pl]
        poly3(under, "soffit")
        top = [(p[0], p[1], p[2] + t) for p in under]
        poly3(top, "roof")
    if fascia:
        for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            bx(min(a[0], b[0]) - 0.02, min(a[1], b[1]) - 0.02, ze - 0.02,
               max(a[0], b[0]) + 0.02, max(a[1], b[1]) + 0.02, ze + t + 0.02, "fascia")
    return zr


# ============================================================ PAVILION =====
def pavilion():
    zf = M.LV_PAV
    zwp = zf + 3.150
    outer = box(M.PAV_X0, M.PAV_Y0, M.PAV_X1, M.PAV_Y1)
    walls = outer.difference(unary_union(list(GS.pav_rooms().values())))
    ops = [(GS.op_box(o), o) for o in M.PAV_OPENINGS]
    ext(walls.difference(unary_union([o[0] for o in ops])), zf, zwp, "plaster")
    for g, o in ops:
        ax, line, a0, a1, sill, head, kind, lab = o
        if sill > 0:
            ext(g, zf, zf + sill, "plaster")
        ext(g, zf + head, zwp, "plaster")
        x0, y0, x1, y1 = g.bounds
        if kind in ("window", "high", "slide"):
            if ax == "y":
                yc = (y0 + y1) / 2
                bx(x0, yc - 0.005, zf + sill + 0.05, x1, yc + 0.005, zf + head - 0.05, "glass")
                for xx in (x0, x1 - 0.05, (x0 + x1) / 2 - 0.025):
                    bx(xx, yc - 0.035, zf + sill, xx + 0.05, yc + 0.035, zf + head, "frame")
                bx(x0, yc - 0.035, zf + head - 0.05, x1, yc + 0.035, zf + head, "frame")
            else:
                xc = (x0 + x1) / 2
                bx(xc - 0.005, y0, zf + sill + 0.05, xc + 0.005, y1, zf + head - 0.05, "glass_obs")
        elif kind in ("door", "door_out"):
            if ax == "y":
                yc = (y0 + y1) / 2
                bx(x0, yc - 0.02, zf, x1, yc + 0.02, zf + head, "wood_door")
            else:
                xc = (x0 + x1) / 2
                bx(xc - 0.02, y0, zf, xc + 0.02, y1, zf + head, "wood_door")
    # sliding doors drawn OPEN: glass panels stacked at one side (override)
    # floors, ceiling, canopy
    for k, r in GS.pav_rooms().items():
        ext(r, zf - 0.01, zf, "floor_tile" if k != "store" else "concrete")
        ext(r, zf + 3.0, zf + 3.03, "ceiling")
    bx(M.PAV_X0, M.PAV_Y0, 0, M.PAV_X1, M.PAV_GY[2] + M.COL / 2, zf - 0.01, "plinth")
    bx(M.PAV_X0, M.PAV_Y1, zf - 0.012, M.PAV_X1, M.PAV_GY[2] + M.COL / 2, zf, "paving_v")
    for x in M.PAV_GX:
        y = M.PAV_GY[2]
        bx(x - M.COL / 2, y - M.COL / 2, zf, x + M.COL / 2, y + M.COL / 2, zwp - M.RING_BEAM, "plaster")
    bx(M.PAV_X0, M.PAV_GY[2] - M.COL / 2, zwp - M.RING_BEAM, M.PAV_X1, M.PAV_GY[2] + M.COL / 2, zwp, "plaster")
    roof_hip(*M.roof_pav(), zwp, spring=(M.PAV_X0, M.PAV_Y0, M.PAV_X1, M.PAV_GY[2] + M.COL / 2))
    common_room(zf)


def common_room(zf):
    r = GS.pav_rooms()["common"]
    x0, y0, x1, y1 = r.bounds
    # L sofa (west + south walls), coffee table, rug
    bx(x0, y0 + 0.9, zf + 0.10, x0 + 0.85, y0 + 3.0, zf + 0.42, "fabric_teal")
    bx(x0, y0 + 0.9, zf + 0.42, x0 + 0.22, y0 + 3.0, zf + 0.85, "fabric_teal")
    bx(x0 + 0.85, y0, zf + 0.10, x0 + 2.6, y0 + 0.85, zf + 0.42, "fabric_teal")
    bx(x0 + 0.85, y0, zf + 0.42, x0 + 2.6, y0 + 0.22, zf + 0.85, "fabric_teal")
    for k in range(3):
        bx(x0 + 0.24, y0 + 1.05 + k * 0.62, zf + 0.42, x0 + 0.40, y0 + 1.5 + k * 0.62, zf + 0.78, "fabric_mustard")
    bx(x0 + 0.6, y0 + 0.6, zf, x0 + 3.0, y0 + 3.1, zf + 0.012, "rug")
    bx(x0 + 1.25, y0 + 1.3, zf + 0.36, x0 + 2.15, y0 + 2.1, zf + 0.40, "wood")
    for (a, b) in ((x0 + 1.3, y0 + 1.35), (x0 + 2.1, y0 + 1.35), (x0 + 1.3, y0 + 2.05), (x0 + 2.1, y0 + 2.05)):
        bx(a - 0.02, b - 0.02, zf, a + 0.02, b + 0.02, zf + 0.36, "wood_dark")
    # study / dining table + 6 chairs
    tx, ty = x0 + 4.05, y0 + 2.15
    bx(tx - 0.9, ty - 0.45, zf + 0.72, tx + 0.9, ty + 0.45, zf + 0.76, "wood")
    for (a, b) in ((tx - 0.82, ty - 0.37), (tx + 0.82, ty - 0.37), (tx - 0.82, ty + 0.37), (tx + 0.82, ty + 0.37)):
        bx(a - 0.025, b - 0.025, zf, a + 0.025, b + 0.025, zf + 0.72, "wood_dark")
    for dx in (-0.55, 0.0, 0.55):
        for sgn in (-1, 1):
            cy = ty + sgn * 0.68
            chair(tx + dx, cy, zf, 180 if sgn > 0 else 0)
    # tea counter on east wall
    bx(x1 - 0.6, y0 + 0.15, zf, x1, y0 + 1.95, zf + 0.85, "cabinet")
    bx(x1 - 0.62, y0 + 0.15, zf + 0.85, x1, y0 + 1.95, zf + 0.89, "stone")
    cyl(x1 - 0.3, y0 + 1.6, zf + 0.89, zf + 1.1, 0.08, "steel")
    # pendant lights + ceiling fans
    for (px_, py_) in ((tx, ty), (x0 + 1.7, y0 + 1.7)):
        cyl(px_, py_, zf + 2.95, zf + 3.0, 0.08, "steel")
        rod_fan(px_, py_, zf + 3.0)
    # plants + wall shelf + noticeboard
    plant(x0 + 0.35, y1 - 0.35, zf, 1.4)
    plant(x1 - 0.35, y1 - 0.35, zf, 1.1)
    bx(x0 + 0.02, y0 + 3.2, zf + 1.15, x0 + 0.05, y0 + 3.9, zf + 1.85, "art")


def chair(cx, cy, z0, rot):
    rbox(cx, cy, z0 + 0.45, 0.42, 0.42, 0.04, rot, "wood")
    off = -0.19 if rot == 0 else 0.19
    rbox(cx, cy + off, z0 + 0.68, 0.42, 0.03, 0.42, rot, "wood")
    for (a, b) in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
        cyl(cx + a, cy + b, z0, z0 + 0.45, 0.015, "wood_dark", 8)


def rod_fan(x, y, zc):
    cyl(x, y, zc - 0.30, zc, 0.012, "steel", 8)
    cyl(x, y, zc - 0.40, zc - 0.30, 0.09, "steel", 16)
    for k in range(3):
        a = 30 + k * 120
        r = 0.42
        rbox(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), zc - 0.36,
             0.62, 0.12, 0.012, a, "wood_dark")


def plant(x, y, z0, hgt, seed=1):
    rnd = random.Random(int(x * 100 + y * 10))
    cyl(x, y, z0, z0 + 0.38, 0.16, "pot", 16)
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        zz = rnd.uniform(0.15, hgt - 0.38)
        rr = rnd.uniform(0.02, 0.10 + 0.18 * zz / hgt)
        sph(x + rr * math.cos(a), y + rr * math.sin(a), z0 + 0.38 + zz,
            rnd.uniform(0.06, 0.11), ("leaf", "leaf2", "leaf3")[k % 3], 0.75)
    cyl(x, y, z0 + 0.38, z0 + hgt * 0.7, 0.012, "trunk", 6)


# ======================================================== UNIT 3 INTERIOR ==
def unit_interior(i=M.TYPICAL_UNIT):
    z = lambda a: F + a
    sp = M.unit_spec(i)
    # bed
    bw = sp.bed_w
    ubx(i, M.IL, 5.4375, z(0.10), M.IL + bw, M.IB, z(0.32), "wood")
    ubx(i, M.IL + 0.02, 5.46, z(0.32), M.IL + bw - 0.02, M.IB - 0.02, z(0.52), "linen")
    ubx(i, M.IL, 5.4375, z(0.50), M.IL + bw, 6.55, z(0.56), "fabric_indigo")
    ubx(i, M.IL + 0.08, 6.92, z(0.52), M.IL + 0.62, 7.30, z(0.66), "linen")
    ubx(i, M.IL + bw - 0.62, 6.92, z(0.52), M.IL + bw - 0.08, 7.30, z(0.66), "linen")
    ubx(i, M.IL, M.IB - 0.05, z(0.32), M.IL + bw, M.IB, z(1.25), "wood")
    # nightstand + lamp
    n0 = M.IL + bw + 0.05
    ubx(i, n0, 6.9375, z(0), n0 + 0.40, 7.3375, z(0.55), "wood")
    cx, cy = U(i, n0 + 0.2, 7.14)
    cyl(cx, cy, z(0.55), z(0.75), 0.03, "steel", 8)
    cyl(cx, cy, z(0.72), z(0.92), 0.13, "lamp", 20)
    # wardrobe (bed side) + open shelves (living side)
    ubx(i, M.IL, 4.0125, z(0), 1.4125, 4.6125, z(2.2), "wood_light")
    ubx(i, 0.75, 4.6125, z(0.05), 0.77, 4.62, z(2.15), "wood_dark")
    for k in range(6):
        zz = k * 0.43
        ubx(i, M.IL, 3.7125, z(zz), 1.4125, 4.0125, z(zz + 0.025), "wood_light")
    ubx(i, M.IL, 3.7125, z(0), M.IL + 0.025, 4.0125, z(2.2), "wood_light")
    ubx(i, 1.3875, 3.7125, z(0), 1.4125, 4.0125, z(2.2), "wood_light")
    rnd = random.Random(7)
    books = ["book1", "book2", "book3", "book4", "book5"]
    for k in range(1, 5):
        zz = k * 0.43 + 0.025
        u = M.IL + 0.05
        while u < 1.30:
            w = rnd.uniform(0.025, 0.05)
            hh = rnd.uniform(0.18, 0.30)
            if rnd.random() < 0.12:
                u += 0.12
                continue
            ubx(i, u, 3.74, z(zz), u + w, 3.97, z(zz + hh), rnd.choice(books))
            u += w + 0.004
    px, py = U(i, 0.45, 3.86)
    cyl(px, py, z(0.025), z(0.20), 0.08, "pot", 12)
    sph(px, py, z(0.30), 0.12, "leaf")
    # kitchenette
    ubx(i, 3.4875, 1.4125, z(0), M.IR, 3.8125, z(0.85), "cabinet")
    ubx(i, 3.4675, 1.4125, z(0.85), M.IR, 3.8125, z(0.89), "stone")
    ubx(i, 3.48, 1.42, z(0.02), 3.49, 2.0, z(0.83), "fridge")
    ubx(i, 3.56, 2.43, z(0.80), 3.98, 2.90, z(0.895), "steel_dark")
    ubx(i, 3.55, 3.22, z(0.89), 4.0, 3.78, z(0.905), "black")
    ubx(i, 3.7375, 1.4125, z(1.50), M.IR, 3.8125, z(2.25), "wood_light")
    ubx(i, M.IR - 0.01, 1.4125, z(0.89), M.IR, 3.8125, z(1.50), "tile_wall")
    ubx(i, 3.70, 3.2, z(1.35), M.IR, 3.8, z(1.50), "steel")
    kx, ky = U(i, 3.75, 2.15)
    cyl(kx, ky, z(0.89), z(1.10), 0.075, "steel", 16)
    for k in range(3):
        jx, jy = U(i, 3.95, 1.6 + k * 0.12)
        cyl(jx, jy, z(0.89), z(1.05), 0.045, "glass_jar", 12)
    # sofa + cushions + rug + coffee table
    s0, s1 = 1.25, 2.75
    ubx(i, M.IL, s0, z(0.10), 0.9125, s1, z(0.42), "fabric_terracotta")
    ubx(i, M.IL, s0, z(0.42), M.IL + 0.22, s1, z(0.86), "fabric_terracotta")
    ubx(i, M.IL, s0, z(0.42), 0.9125, s0 + 0.18, z(0.62), "fabric_terracotta")
    ubx(i, M.IL, s1 - 0.18, z(0.42), 0.9125, s1, z(0.62), "fabric_terracotta")
    ubx(i, M.IL + 0.22, s0 + 0.18, z(0.42), 0.9125, s1 - 0.18, z(0.52), "fabric_terracotta2")
    ubx(i, M.IL + 0.24, s0 + 0.30, z(0.52), M.IL + 0.40, s0 + 0.72, z(0.84), "fabric_mustard")
    ubx(i, M.IL + 0.24, s1 - 0.72, z(0.52), M.IL + 0.40, s1 - 0.30, z(0.84), "fabric_indigo")
    ubx(i, 0.95, 1.30, z(0), 2.05, 2.70, z(0.012), "rug")
    ubx(i, 1.15, 1.70, z(0.36), 1.60, 2.30, z(0.40), "wood")
    for (a, b) in ((1.19, 1.74), (1.56, 1.74), (1.19, 2.26), (1.56, 2.26)):
        ubx(i, a - 0.02, b - 0.02, z(0), a + 0.02, b + 0.02, z(0.36), "wood_dark")
    # desk under W1 + chair + laptop + lamp
    ubx(i, 0.8125, M.IF, z(0.72), 2.0125, 0.6625, z(0.76), "wood")
    for a in (0.84, 1.98):
        ubx(i, a - 0.02, M.IF + 0.05, z(0), a + 0.02, 0.62, z(0.72), "wood_dark")
    cx, cy = U(i, 1.41, 0.98)
    chair(cx, cy, F, 180)
    ubx(i, 1.20, 0.25, z(0.76), 1.55, 0.48, z(0.775), "black")
    lx, ly = U(i, 1.85, 0.40)
    cyl(lx, ly, z(0.76), z(1.15), 0.015, "steel", 8)
    cyl(lx, ly, z(1.10), z(1.22), 0.08, "lamp", 16)
    # dining table + 2 chairs
    dx_, dy_ = U(i, 2.60, 2.85)
    cyl(dx_, dy_, z(0.72), z(0.75), 0.35, "wood", 32)
    cyl(dx_, dy_, z(0), z(0.72), 0.04, "wood_dark", 12)
    for du, rot in ((-0.5, 0), (0.5, 0)):
        cx, cy = U(i, 2.60 + du, 2.85)
        chair(cx, cy, F, 90 if du < 0 else 270)
    # ceiling fan + pendant
    fx, fy = U(i, 1.7, 2.1)
    rod_fan(fx, fy, M.LV_CEIL)
    px, py = U(i, 2.6, 2.85)
    cyl(px, py, z(2.35), M.LV_CEIL, 0.005, "black", 6)
    cyl(px, py, z(2.24), z(2.36), 0.13, "lamp_shade", 24)
    # curtains (linen) at W1 and W2
    for (u0, u1) in ((0.40, 0.66), (2.36, 2.62)):
        ubx(i, u0, M.IF + 0.05, z(0.30), u1, M.IF + 0.08, z(2.35), "curtain")
    for (u0, u1) in ((0.26, 0.50), (1.92, 2.16)):
        ubx(i, u0, M.IB - 0.08, z(0.95), u1, M.IB - 0.05, z(2.35), "curtain")
    ubx(i, 0.3, M.IF + 0.06, z(2.36), 2.7, M.IF + 0.09, z(2.38), "steel")
    # art on party wall above sofa + plant by window
    ubx(i, M.IL, 1.60, z(1.25), M.IL + 0.03, 2.40, z(1.85), "art")
    plant(*U(i, 2.25, 0.45), F, 1.3)
    # bathroom fittings (wet room)
    wu, wv = sp.wc
    ubx(i, wu - 0.18, wv - 0.24, z(0.40), wu, wv + 0.24, z(0.85), "ceramic")
    ubx(i, wu - 0.62, wv - 0.18, z(0.0), wu - 0.18, wv + 0.18, z(0.40), "ceramic")
    ubx(i, wu - 0.60, wv - 0.19, z(0.40), wu - 0.16, wv + 0.19, z(0.43), "black")
    bu, bv = sp.basin
    ubx(i, bu, bv - 0.25, z(0.78), bu + 0.42, bv + 0.25, z(0.88), "ceramic")
    ubx(i, bu, bv - 0.30, z(1.10), bu + 0.02, bv + 0.30, z(1.70), "mirror")
    ubx(i, M.BATH_U0, sp.shower_v - 0.005, z(0.0), M.BATH_U0 + 0.9, sp.shower_v + 0.005, z(2.0), "glass")
    ubx(i, M.BATH_U0, M.IB - 0.012, z(0.0), M.IR, M.IB, z(2.1), "tile_wall")
    ubx(i, M.IR - 0.012, sp.shower_v, z(0.0), M.IR, M.IB, z(2.1), "tile_wall")
    sx_, sy_ = U(i, M.IR - 0.35, M.IB - 0.30)
    cyl(sx_, sy_, z(2.0), z(2.03), 0.09, "steel", 16)
    ubx(i, M.BATH_U0 + 0.1, M.IB - 0.12, z(0.0), M.IR - 0.1, M.IB - 0.06, z(0.005), "steel_dark")
    # storage deck items above bath
    for k, (a, b) in enumerate(((2.65, 3.3), (3.4, 4.0))):
        ubx(i, a, sp.bath_v0 + 0.3, F + M.BATH_CEIL + 0.04, b, sp.bath_v0 + 0.9,
            F + M.BATH_CEIL + 0.38 - k * 0.08, "suitcase" if k == 0 else "basket")


def veranda_life():
    for i in range(1, M.N_UNITS + 1):
        # bench under W1 + door mat + plants by the screen
        ubx(i, 0.75, -0.50, F + 0.40, 2.25, -0.14, F + 0.45, "wood")
        for a in (0.85, 2.15):
            ubx(i, a - 0.03, -0.48, F, a + 0.03, -0.16, F + 0.40, "wood_dark")
        ubx(i, 3.05, -0.75, F, 3.92, -0.14, F + 0.012, "mat")
        x, y = U(i, 4.05, -1.05)
        plant(x, y, F, 1.0 + 0.2 * (i % 2))


# ============================================================= SITE ========
def site():
    W, D = M.SITE_W, M.SITE_D
    bx(-30, -30, -0.05, 60, 60, -0.01, "ground_far")
    bx(0, 0, -0.01, W, D, 0.0, "grass")
    pav, steps, aprons = GS.paving()
    ext(pav, 0.0, 0.012, "paving")
    ext(aprons, 0.0, 0.012, "concrete")
    fp = G.footprints()
    ext(fp["aisle"], 0.0, 0.01, "pavers")
    ext(fp["bays"], 0.0, 0.008, "grasspave")
    # boundary walls
    t = M.BWALL_T
    bx(0, 0, 0, t, D, 2.1, "plaster_warm")
    bx(0, D - t, 0, W, D, 2.1, "plaster_warm")
    bx(W - t, 0, 0, W, D, 2.1, "plaster_warm")
    full, front = GS.boundary()
    ext(front, 0, 0.9, "plaster_warm")
    # pergola
    px, py, pw, pd = M.PERGOLA
    for (x, y) in ((px, py), (px + pw, py), (px, py + pd), (px + pw, py + pd)):
        bx(x - 0.075, y - 0.075, 0, x + 0.075, y + 0.075, 2.7, "wood_dark")
    for y in (py, py + pd):
        bx(px - 0.3, y - 0.05, 2.6, px + pw + 0.3, y + 0.05, 2.8, "wood_dark")
    yy = py - 0.2
    while yy < py + pd + 0.2:
        bx(px - 0.1, yy, 2.8, px + pw + 0.1, yy + 0.05, 2.87, "wood")
        yy += 0.25
    for yb in (py + 0.30, py + pd - 0.75):
        bx(px + 0.6, yb, 0.42, px + pw - 0.6, yb + 0.45, 0.46, "wood")
        for xx in (px + 0.75, px + pw - 0.85):
            bx(xx, yb + 0.05, 0, xx + 0.1, yb + 0.40, 0.42, "concrete")
    bx(px + 0.9, py + pd / 2 - 0.4, 0.72, px + pw - 0.9, py + pd / 2 + 0.4, 0.76, "wood")
    for xx in (px + 1.05, px + pw - 1.15):
        bx(xx, py + pd / 2 - 0.3, 0, xx + 0.1, py + pd / 2 + 0.3, 0.72, "concrete")
    # security + bike shelter (massing)
    sx0, sy0, sx1, sy1 = M.SEC
    bx(sx0, sy0, 0, sx1, sy1, 2.6, "plaster")
    roof_hip(sx0 - 0.45, sy0 - 0.45, sx1 + 0.45, sy1 + 0.45, 2.6, spring=(sx0, sy0, sx1, sy1))
    # trees
    rnd = random.Random(3)
    for (x, y, r) in M.TREES:
        hgt = 3.2 + 2.0 * r
        add("tree", "leaf", c=[x, y], h=hgt, r=r, seed=rnd.randint(0, 999))
    # distant context: neighbouring trees + houses outside the plot
    for k in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(24, 38)
        x, y = 15 + rr * math.cos(a), 12 + rr * math.sin(a)
        add("tree", "leaf_far", c=[x, y], h=rnd.uniform(6, 10), r=rnd.uniform(2.0, 3.5), seed=k)
    for (x0, y0, x1, y1) in ((-14, 4, -4, 14), (-14, 18, -3, 28), (34, 3, 44, 12), (34, 16, 45, 27),
                             (5, 29, 16, 38), (19, 29, 29, 37)):
        bx(x0, y0, 0, x1, y1, 3.4, "plaster_warm")
        roof_hip(x0 - 0.6, y0 - 0.6, x1 + 0.6, y1 + 0.6, 3.4, spring=(x0, y0, x1, y1))


def sun(decl, hour):
    alt, az = SO.sun(decl, hour)
    a, z_ = math.radians(alt), math.radians(az)
    return [math.cos(a) * math.sin(z_), math.cos(a) * math.cos(z_), math.sin(a)], alt, az


def build(path="render/scene.json"):
    OUT.clear()
    block()
    unit_interior()
    veranda_life()
    pavilion()
    site()
    views = {}
    i = M.TYPICAL_UNIT
    # 1 living/study looking south to veranda + courtyard (21 Dec 15:30 solar)
    e = U(i, 3.05, 3.60); t = U(i, 1.25, -2.5)
    views["living"] = dict(eye=[e[0], e[1], F + 1.45], target=[t[0], t[1], F + 1.40], fov=80,
                           sun=sun(SO.SOLSTICE_DEC, 16.67), title="Living / study")
    # 2 sleeping zone looking north-west (bed, wardrobe, rear window, storage deck)
    e = U(i, 1.98, 4.62); t = U(i, 1.05, 7.4)
    views["sleeping"] = dict(eye=[e[0], e[1], F + 1.45], target=[t[0], t[1], F + 1.30], fov=92, shift=0.10,
                             sun=sun(SO.SOLSTICE_DEC, 10.0), title="Sleeping zone")
    # 3 common room looking north to courtyard
    r = GS.pav_rooms()["common"].bounds
    views["common"] = dict(eye=[r[0] + 0.6, r[1] + 0.55, M.LV_PAV + 1.55],
                           target=[r[0] + 4.2, M.PAV_GY[1] + 6.0, M.LV_PAV + 1.45], fov=74,
                           sun=sun(SO.SOLSTICE_DEC, 15.0), title="Common room")
    # 4 veranda looking east along the walkway (morning sun)
    views["veranda"] = dict(eye=[M.GRID_X[0] + 1.6, M.GRID_Y["A"] + 0.75, F + 1.55],
                            target=[M.GRID_X[6], M.GRID_Y["A"] + 1.55, F + 1.35], fov=66,
                            sun=sun(SO.SOLSTICE_DEC, 9.0), title="Veranda")
    # window "area lights" for the interior views: (cx, cy, cz, w, h, nx, ny, intensity)
    def unit_windows(k_front, k_rear):
        out = []
        for op in M.unit_openings(i):
            if op.wall not in ("front", "rear"):
                continue
            g = G.opening_box(i, op)
            x0, y0, x1, y1 = g.bounds
            zc = F + (op.sill + op.head) / 2
            if op.wall == "front":
                out.append([(x0 + x1) / 2, y1 + 0.02, zc, x1 - x0, op.head - op.sill, 0, 1, k_front])
            else:
                out.append([(x0 + x1) / 2, y0 - 0.02, zc, x1 - x0, op.head - op.sill, 0, -1, k_rear])
        return out
    views["living"]["windows"] = unit_windows(5.0, 2.5)
    views["sleeping"]["windows"] = unit_windows(4.0, 3.5)
    cw = []
    for o in M.PAV_OPENINGS:
        ax, line, a0, a1, sill, head, kind, lab = o
        if ax == "y" and kind in ("window", "slide", "high"):
            n = -1 if line == M.PAV_GY[1] else 1
            yy = line + n * (h + 0.02)
            cw.append([(a0 + a1) / 2, yy, M.LV_PAV + (sill + head) / 2, a1 - a0, head - sill, 0, n,
                       5.0 if line == M.PAV_GY[1] else 2.5])
    views["common"]["windows"] = cw
    views["living"]["exposure"] = 1.35
    views["sleeping"]["exposure"] = 1.35
    views["common"]["exposure"] = 1.3
    views["veranda"]["exposure"] = 0.95
    views["veranda"]["ao"] = False
    views["courtyard"] = dict(eye=[20.2, 9.9, 1.60], target=[5.0, 12.4, 1.6], fov=76,
                              sun=sun(SO.SOLSTICE_DEC, 9.5), exposure=1.0, ao=False)
    views["cutaway"] = dict(ortho=True, dir=[202, 47], center=[M.GRID_X[2] + 2.1, 17.6, 1.3], size=12.8,
                            clip=[M.GRID_X[2] - 0.12, M.PLINTH_Y0 - 0.9, M.GRID_X[3] + 0.12, M.BAR_Y1 + 0.7, F + 2.30],
                            bg="#ffffff", sun=sun(SO.SOLSTICE_DEC, 13.0), exposure=1.15, ao=False,
                            shadow_size=14)
    json.dump(dict(objects=OUT, views=views), open(path, "w"))
    return len(OUT)


if __name__ == "__main__":
    print("objects:", build())
