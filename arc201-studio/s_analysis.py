"""A-01 / A-02  Site analysis sheets."""
import math
from shapely.geometry import box, Point, LineString
import model as M
import geom as G
import solar as SO
from cad import (Sheet, View, north_arrow, scale_bar, notes_block, paper_arrow, view_arrow,
                 panel_title, legend_item, INK, GREY, LGREY, PAVE, PAVE_D, GRASS, GRASS_D,
                 TREE, TREE_D, WATER, ACCENT, SUN, WIND, DUST, white, rgb)

PX0, PX1 = 21.0, 181.0         # panel column origins (paper mm)
PY_TOP, PY_BOT = 280.0, 143.0  # panel title baselines
SCALE_D = 400                  # site diagram scale
SOX, SOY = 16.0, -100.0        # site SW corner offset from panel origin
TXO, TXW = 106.0, 49.0         # annotation column offset / width

def site_view(s, X, Y):
    """Site diagram view whose SW site corner sits at paper X,Y."""
    return View(s, SCALE_D, ox=X, oy=Y, mx0=0, my0=0)


def base(v, road_d=4.0):
    """Site base clipped road (shows 4 m of road corridor)."""
    W, D = M.SITE_W, M.SITE_D
    v.rect(-0.8, -road_d, W + 0.8, -M.VERGE, None, fill=rgb("#e4e4e4"))
    v.rect(-0.8, -M.VERGE, W + 0.8, 0, None, fill=rgb("#eef0ea"))
    v.line(-0.8, -M.VERGE, W + 0.8, -M.VERGE, "f", GREY)
    v.text(W / 2, -road_d + 0.55, "ACCESS ROAD", 1.5, "Sans-B", anchor="c", color=GREY)
    return G.site_base(v, ghost=True, road=False, labels=False)


def boundary_trees(v, which=("W", "S", "N", "E"), r=1.15):
    pts = []
    if "W" in which:
        pts += [(0.95, y) for y in (8.0, 12.2, 16.4, 20.6)]
    if "N" in which:
        pts += [(x, 24.0) for x in (4.5, 10.5, 16.5, 22.5)]
    if "S" in which:
        pts += [(x, 0.9) for x in (1.4, 5.2, 9.0, 12.2)]
    if "E" in which:
        pts += [(29.35, y) for y in (13.5, 17.5, 21.5)]
    for k, (x, y) in enumerate(pts):
        v.tree(x, y, r, seed=k + 3)


# ------------------------------------------------------------- PANEL 1 ----
def panel_sunpath(s, X, Y):
    panel_title(s, X, Y, 1, "SUN PATH — ABUJA 9.08° N",
                "Stereographic projection, apparent solar time. Computed, not traced.")
    R = 47.0
    cx, cy = X + 52, Y - 62
    c = s.c
    # rings
    for alt in range(0, 90, 10):
        r = R * math.tan(math.radians(90 - alt) / 2)
        s.pen("t" if alt == 0 else "hair", INK if alt == 0 else LGREY)
        c.circle(cx, cy, r, stroke=1, fill=0)
        if 0 < alt <= 80 and alt % 20 == 0:
            s.text(cx + 0.6, cy - r + 0.5, f"{alt}°", 1.4, color=GREY)
    for az in range(0, 360, 10):
        a = math.radians(az)
        r0 = R if az % 30 else R * math.tan(math.radians(80) / 2)
        s.line(cx + R * math.sin(a), cy + R * math.cos(a), cx + (R + (1.6 if az % 30 == 0 else 0.8)) * math.sin(a),
               cy + (R + (1.6 if az % 30 == 0 else 0.8)) * math.cos(a), "f")
        if az % 30 == 0:
            s.line(cx, cy, cx + R * math.sin(a), cy + R * math.cos(a), "hair", LGREY)
            lab = {0: "N", 90: "E", 180: "S", 270: "W"}.get(az, f"{az}°")
            bold = lab in "NESW"
            s.text(cx + (R + 4.2) * math.sin(a), cy + (R + 4.2) * math.cos(a) - 0.7, lab,
                   2.6 if bold else 1.6, "Sans-B" if bold else "Sans", anchor="c")

    def proj(alt, az):
        r = R * math.tan(math.radians(90 - alt) / 2)
        return cx + r * math.sin(math.radians(az)), cy + r * math.cos(math.radians(az))

    dates = [("21 JUN", 172, SUN, "x"), ("21 MAY / JUL", 141, SUN, "hair"),
             ("21 APR / AUG", 111, SUN, "hair"), ("21 MAR / SEP", 80, SUN, "m"),
             ("21 FEB / OCT", 52, SUN, "hair"), ("21 JAN / NOV", 21, SUN, "hair"),
             ("21 DEC", 355, SUN, "x")]
    curves = {}
    for name, n, col, w in dates:
        d = SO.declination(n)
        pts = []
        t = 5.0
        while t <= 19.0:
            alt, az = SO.sun(d, t)
            if alt >= 0:
                pts.append(proj(alt, az))
            t += 0.1
        curves[name] = (d, pts)
        p = c.beginPath(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        s.pen({"x": 0.55, "m": 0.35, "hair": 0.18}[w], col)
        c.drawPath(p, stroke=1, fill=0)
    # hour lines
    for hr in range(6, 19):
        pts = []
        for name, n, *_ in dates:
            alt, az = SO.sun(SO.declination(n), hr)
            if alt > 0:
                pts.append(proj(alt, az))
        if len(pts) > 1:
            p = c.beginPath(); p.moveTo(*pts[0])
            for q in pts[1:]:
                p.lineTo(*q)
            s.pen("hair", GREY); c.drawPath(p, stroke=1, fill=0)
        alt, az = SO.sun(SO.declination(355), hr)
        if alt > 3:
            x, y = proj(alt, az)
            s.text(x, y - 3.0, f"{hr:02d}", 1.5, "Sans-B", anchor="c", color=SUN)
    # curve labels at the 15:00 point of each key date, offset outward
    for name, d, dy, hr in (("21 JUN", SO.SOLSTICE_JUN, 2.0, 15.5), ("21 MAR / SEP", 0.0, 1.2, 15.5),
                            ("21 DEC", SO.SOLSTICE_DEC, 2.2, 16.5)):
        alt, az = SO.sun(d, hr)
        x, y = proj(alt, az)
        s.text(x - 1.0, y + dy, name, 1.6, "Sans-B", anchor="r", color=SUN)
    # zenith mark
    s.line(cx - 1.2, cy, cx + 1.2, cy, "f"); s.line(cx, cy - 1.2, cx, cy + 1.2, "f")

    # data table
    TX = X + 108
    ty = Y - 12
    s.text(TX, ty, "KEY SOLAR DATA", 1.9, "Sans-B")
    ty -= 3.6
    rows = [("", "NOON ALT.", "RISE / SET AZ.", "DAY")]
    for nm, d, side in (("21 Jun", SO.SOLSTICE_JUN, "N"), ("21 Mar/Sep", 0.0, "S"),
                        ("21 Dec", SO.SOLSTICE_DEC, "S")):
        ra = SO.sunrise_az(d)
        rows.append((nm, f"{SO.noon_alt(d):.1f}° {side}", f"{ra:.0f}° / {360 - ra:.0f}°",
                     f"{SO.day_length(d):.1f} h"))
    for k, r in enumerate(rows):
        for j, (cxo, t) in enumerate(zip((0, 13, 25, 40), r)):
            s.text(TX + cxo, ty, t, 1.55, "Sans-B" if k == 0 or j == 0 else "Sans",
                   color=GREY if k == 0 else INK)
        ty -= 3.0
    # overhead sun dates
    od = [n for n in range(1, 366) if abs(SO.declination(n) - M.LAT) < 0.2]
    import datetime
    f = lambda n: (datetime.date(2026, 1, 1) + datetime.timedelta(n - 1)).strftime("%d %b")
    ty -= 1.4
    ty = s.para(TX, ty, f"Sun directly overhead at noon around {f(od[0])} and {f(od[-1])}.", 1.6, 46)
    # morning sun at 30 deg
    def t_alt(d, target):
        t = 6.0
        while t < 12:
            if SO.sun(d, t)[0] >= target:
                return t
            t += 0.01
    t30 = t_alt(0.0, 30.0)
    hh = int(t30); mm_ = int(round((t30 - hh) * 60))
    ty -= 1.0
    ty = s.para(TX, ty, f"Sun stays below 30° until about {hh:02d}:{mm_:02d} and again after "
                f"{24 - hh - 1:02d}:{60 - mm_:02d} (equinox). Low sun from the east and west "
                "cannot be stopped by overhangs, so the end walls are left blank.", 1.6, 46)
    ty -= 1.0
    ty = s.para(TX, ty, "From mid-April to late August the noon sun is NORTH of the zenith; "
                "for the rest of the year it is south. Both long facades need shading, "
                "and overhangs work because noon altitudes never drop below 57°.", 1.6, 46)


# ------------------------------------------------------------- PANEL 2 ----
def panel_heat(s, X, Y):
    panel_title(s, X, Y, 2, "SUN + HEAT EXPOSURE",
                f"Site 1:{SCALE_D}. Long axis E–W: short blank ends take the low sun.")
    v = site_view(s, X + SOX, Y + SOY)
    base(v)
    boundary_trees(v, ("W",))
    fp = G.footprints()
    # exposure marking on facades
    def edge(x0, y0, x1, y1, col, w=1.4):
        v.line(x0, y0, x1, y1, w, col)
    edge(M.BAR_X0, M.BAR_Y0, M.BAR_X0, M.BAR_Y1, ACCENT, 1.6)          # west end
    edge(M.PAV_X0, M.PAV_Y0, M.PAV_X0, M.PAV_Y1, ACCENT, 1.6)
    edge(M.BAR_X1, M.BAR_Y0, M.BAR_X1, M.BAR_Y1, SUN, 1.6)             # east end
    edge(M.BAR_X0, M.PLINTH_Y0, M.BAR_X1, M.PLINTH_Y0, rgb("#7aa25a"), 1.0)
    edge(M.BAR_X0, M.BAR_Y1, M.BAR_X1, M.BAR_Y1, rgb("#7aa25a"), 1.0)
    # sun rays: sunrise / sunset azimuths for Jun, Eq, Dec
    cx, cy = M.SITE_W / 2, (M.BAR_Y0 + M.BAR_Y1) / 2
    for d, lab in ((SO.SOLSTICE_JUN, "21 Jun"), (0.0, "Equinox"), (SO.SOLSTICE_DEC, "21 Dec")):
        ra = SO.sunrise_az(d)
        for az, pre in ((ra, "rise"), (360 - ra, "set")):
            a = math.radians(az)
            r0, r1 = 15.6, 19.6
            x0, y0 = cx + r1 * math.sin(a), cy + r1 * math.cos(a)
            x1, y1 = cx + r0 * math.sin(a), cy + r0 * math.cos(a)
            view_arrow(v, [(x0, y0), (x1, y1)], 0.45, SUN, 1.4)
            v.text(x0, y0 + (0.7 if math.cos(a) >= -0.01 else -1.5), f"{lab} {az:.0f}°", 1.25,
                   anchor="c", color=SUN)
    # noon sun notes
    v.text(cx, M.SITE_D + 4.2, "Apr–Aug: noon sun from the NORTH (75.6° on 21 Jun)", 1.4,
           anchor="c", color=SUN)
    v.text(cx, -M.VERGE - 3.6, "Sep–Mar: noon sun from the SOUTH (57.5° on 21 Dec)", 1.4,
           anchor="c", color=SUN)
    # annotations right
    TX = X + TXO
    ty = Y - 14
    for col, head, body in (
        (ACCENT, "WEST (hottest, 13:00–18:00)", "Blank 225 end walls, no west glazing. Trees on the west "
                                               "boundary shade the walls; 600 hip-roof overhang."),
        (SUN, "EAST (morning)", "Blank end wall; morning sun is milder and dries the veranda after rain."),
        (rgb("#7aa25a"), "SOUTH + NORTH (long sides)", "All windows face N or S. South: 2.4 m veranda. "
                                                       f"North: {M.EAVE*1000:.0f} eaves + {M.HOOD*1000:.0f} hoods."),
        (GREY, "PAVILION", "Its blank west wall shields the courtyard from the afternoon sun."),
    ):
        s.line(TX, ty + 0.6, TX + 4, ty + 0.6, 1.4, col)
        s.text(TX + 5.5, ty, head, 1.7, "Sans-B")
        ty = s.para(TX + 5.5, ty - 2.6, body, 1.55, TXW - 6) - 1.2
    north_arrow(s, X + 150, Y - 4, 3.2)


# ------------------------------------------------------------- PANEL 3 ----
def sunlit_windows(facade_az, tip, sill_pt, d):
    """Times (solar) when direct sun reaches the window sill line."""
    cut = math.degrees(math.atan((tip[1] - sill_pt[1]) / abs(sill_pt[0] - tip[0])))
    lit = []
    t = 5.5
    while t <= 18.5:
        alt, az = SO.sun(d, t)
        if alt > 0:
            pa = SO.profile_angle(alt, az, facade_az)
            if pa is not None and pa < cut:
                lit.append((t, alt))
        t += 1 / 60
    return lit, cut


def fmt_ranges(lit):
    if not lit:
        return "never", 0.0
    runs, cur = [], [lit[0]]
    for p in lit[1:]:
        if p[0] - cur[-1][0] > 0.05:
            runs.append(cur); cur = [p]
        else:
            cur.append(p)
    runs.append(cur)
    hm = lambda t: f"{int(t):02d}:{int(round((t - int(t)) * 60)) % 60:02d}"
    txt = []
    for r in runs:
        t0, t1 = r[0][0], r[-1][0]
        if t0 < 12 < t1:
            txt.append(f"{hm(t0)}–{hm(t1)}")
        elif t1 <= 12:
            txt.append(f"until {hm(t1)}")
        else:
            txt.append(f"after {hm(t0)}")
    return " and ".join(txt), max(a for _, a in lit)


def panel_shading(s, X, Y):
    panel_title(s, X, Y, 3, "SHADING CHECK — SECTION THROUGH A UNIT",
                "1:150. Same geometry as Section A–A (A-07); angles computed from it.")
    k = 1000.0 / 150
    y0m = M.PLINTH_Y0 - 1.6
    ox, oz = X + 14, Y - 74
    def P(y, z):
        return ox + (y - y0m) * k, oz + z * k
    c = s.c
    s.line(*P(y0m, 0), *P(M.BAR_Y1 + 1.6, 0), "m")
    pl = [P(M.PLINTH_Y0, 0), P(M.PLINTH_Y0, M.LV_FFL), P(M.BAR_Y1, M.LV_FFL), P(M.BAR_Y1, 0)]
    p = c.beginPath(); p.moveTo(*pl[0])
    for q in pl[1:]:
        p.lineTo(*q)
    p.close(); c.setFillColor(rgb("#d9d9d9")); s.pen("t"); c.drawPath(p, stroke=1, fill=1)
    W = {op.tag: op for op in M.UNIT_OPENINGS}
    F = M.LV_FFL
    def wall(yc, holes):
        y_a, y_b = yc - M.T_EXT / 2, yc + M.T_EXT / 2
        zs = [F] + [z for hh in holes for z in hh] + [M.LV_WALLPLATE]
        for z0, z1 in zip(zs[0::2], zs[1::2]):
            s.rect(*P(y_a, z0), (y_b - y_a) * k, (z1 - z0) * k, pen="t", fill=rgb("#555555"))
        for (z0, z1) in holes:
            s.line(*P(yc, z0), *P(yc, z1), "f")
    wall(M.GRID_Y["B"], [(F + W["W1"].sill, F + W["W1"].head)])
    wall(M.GRID_Y["C"], [(F + W["W2"].sill, F + W["W2"].head)])
    hz = F + W["W2"].head
    s.rect(*P(M.BAR_Y1, hz), M.HOOD * k, 0.1 * k, pen="t", fill=rgb("#555555"))
    s.rect(*P(M.GRID_Y["A"] - M.COL / 2, F), M.COL * k, (M.LV_WALLPLATE - F) * k, pen="t",
           fill=rgb("#888888"))
    s.line(*P(M.GRID_Y["B"] + 0.1125, M.LV_CEIL), *P(M.GRID_Y["C"] - 0.1125, M.LV_CEIL), "f", GREY)
    T = M.TAN
    ya, yb = M.GRID_Y["A"] - M.COL / 2, M.BAR_Y1
    zr, ze = M.ridge_level_bar(), M.LV_WALLPLATE - M.EAVE * T
    roof = [P(ya - M.EAVE, ze), P((ya + yb) / 2, zr), P(yb + M.EAVE, ze)]
    s.pen("h"); p = c.beginPath(); p.moveTo(*roof[0]); p.lineTo(*roof[1]); p.lineTo(*roof[2])
    c.drawPath(p, stroke=1, fill=0)
    tip_s = (ya - M.EAVE, ze)
    sill1 = (M.BAR_Y0, F + W["W1"].sill)
    cut1 = math.degrees(math.atan((tip_s[1] - sill1[1]) / (sill1[0] - tip_s[0])))
    for alt, col, lab, L in ((SO.noon_alt(SO.SOLSTICE_DEC), SUN, "21 Dec noon 57.5°", 2.2),
                             (cut1, ACCENT, f"W1 cut-off {cut1:.1f}°", 2.4)):
        y1 = tip_s[0] - L * math.cos(math.radians(alt)); z1 = tip_s[1] + L * math.sin(math.radians(alt))
        t_floor = (tip_s[1] - F) / math.tan(math.radians(alt))
        yend = min(tip_s[0] + t_floor, M.BAR_Y0)
        zend = tip_s[1] - (yend - tip_s[0]) * math.tan(math.radians(alt))
        paper_arrow(s, [P(y1, z1), P(*tip_s), P(yend, zend)], 0.45, col, 1.5,
                    dash=None if col == SUN else [1.5, 0.8])
        s.text(*P(y1 - 0.1, z1 + (0.2 if col == SUN else -0.45)), lab, 1.45, "Sans-B",
               anchor="r", color=col)
    tip_n = (yb + M.EAVE, ze)
    alt = SO.noon_alt(SO.SOLSTICE_JUN)
    L = 2.6
    y1 = tip_n[0] + L * math.cos(math.radians(alt)); z1 = tip_n[1] + L * math.sin(math.radians(alt))
    zhit = tip_n[1] - M.EAVE * math.tan(math.radians(alt))
    paper_arrow(s, [P(y1, z1), P(*tip_n), P(M.BAR_Y1, zhit)], 0.45, SUN, 1.5)
    s.text(*P(y1 - 0.1, z1 + 0.18), "21 Jun noon 75.6°", 1.45, "Sans-B", anchor="r", color=SUN)
    s.text(*P(M.GRID_Y["B"] + 0.35, F + 1.25), "W1", 1.5, "Sans-B")
    s.text(*P(M.GRID_Y["C"] - 0.75, F + 1.25), "W2", 1.5, "Sans-B")
    s.text(*P(M.GRID_Y["A"] + 0.25, F + 0.12), "VERANDA", 1.3, color=GREY)
    s.text(*P(y0m, -0.55), "S  courtyard ±0.000", 1.4, "Sans-B")
    s.text(*P(M.BAR_Y1 + 1.6, -0.55), "N", 1.4, "Sans-B", anchor="r")
    # computed results
    sill2 = (M.BAR_Y1, F + W["W2"].sill)
    hood_tip = (M.BAR_Y1 + M.HOOD, hz)
    TX = X + TXO
    ty = Y - 14
    s.text(TX, ty, "WHEN DOES SUN REACH THE SILL?", 1.7, "Sans-B")
    s.text(TX, ty - 2.6, "solar time; computed minute by minute", 1.45, color=GREY)
    ty -= 6.2
    for nm, d in (("21 Jun", SO.SOLSTICE_JUN), ("Equinox", 0.0), ("21 Dec", SO.SOLSTICE_DEC)):
        s.text(TX, ty, nm, 1.6, "Sans-B")
        for tag, fac, tip, sill in (("W1 (S)", 180.0, tip_s, sill1), ("W2 (N)", 0.0, hood_tip, sill2)):
            lit, cut = sunlit_windows(fac, tip, sill, d)
            rng, amax = fmt_ranges(lit)
            txt = f"{tag}: {rng}" + (f"  (sun ≤ {amax:.0f}°)" if lit else "")
            s.text(TX + 11, ty, txt, 1.5)
            ty -= 2.6
        ty -= 0.8
    _, c2 = sunlit_windows(0.0, hood_tip, sill2, 0.0)
    s.para(TX, ty - 0.6, f"Cut-off angles: W1 {cut1:.1f}° (veranda eave), W2 {c2:.1f}° "
           f"({M.HOOD*1000:.0f} hood). Any sun that gets in is low, weak morning or evening sun.",
           1.45, TXW, color=GREY)


# ------------------------------------------------------------- PANEL 4 ----
def panel_wind(s, X, Y):
    panel_title(s, X, Y, 4, "WIND + VENTILATION",
                f"Site 1:{SCALE_D}. Seasonal winds (direction only; no wind-rose data supplied).")
    v = site_view(s, X + SOX, Y + SOY)
    base(v)
    boundary_trees(v, ("N", "E", "W"), r=1.05)
    # SW monsoon
    for (x0, y0) in ((-6.0, 1.0), (-6.0, 7.5), (-6.0, 14.0)):
        view_arrow(v, [(x0, y0), (x0 + 4.6, y0 + 4.6)], 0.7, WIND, 2.0)
    # flow through courtyard and units (S->N)
    for x in (4.5, 8.7, 12.9, 17.1, 21.3, 25.5):
        view_arrow(v, [(x, M.PLINTH_Y0 - 1.6), (x, M.BAR_Y1 + 1.0)], 0.35, WIND, 1.3, dash=[1.4, 0.7])
    view_arrow(v, [(15.8, 0.5), (16.4, 6.5), (14.5, 10.0)], 0.5, WIND, 1.5)
    # Harmattan NE
    for (x0, y0) in ((20.0, 32.5), (25.0, 32.5), (30.0, 32.5)):
        view_arrow(v, [(x0, y0), (x0 - 4.2, y0 - 4.2)], 0.9, DUST, 2.2)
    v.text(9.5, 31.0, "NE HARMATTAN", 1.6, "Sans-B", anchor="r", color=DUST)
    v.text(9.5, 29.6, "Nov–Mar · dry, dusty", 1.4, anchor="r", color=DUST)
    v.text(-6.2, 22.6, "SW MONSOON", 1.6, "Sans-B", color=WIND)
    v.text(-6.2, 21.2, "Apr–Oct · moist", 1.4, color=WIND)
    # buffer band hatch on N + E
    nb = box(0, M.BAR_Y1 + 0.6, M.SITE_W, M.SITE_D)
    v.hatch(nb, 45, 1.4, "hair", DUST)
    TX = X + TXO
    ty = Y - 14
    for col, head, body in (
        (WIND, "CROSS-VENTILATION", "Single-loaded units with windows on both long walls; SW and S "
                                    "breezes run straight through each unit (S → N)."),
        (WIND, "COURTYARD", "Open to the south-east and kept low on the south (single-storey "
                            "pavilion), so breezes reach the courtyard and the shaded lawn cools the air."),
        (DUST, "HARMATTAN SHIELD", "Rear 2.4 m planted strip, dense hedge and a 2.1 m boundary "
                                   "wall on N + E; rear windows screened; blank east end wall."),
        (GREY, "ROOF", "25° hipped roof with ridge vents lets hot roof-space air escape."),
    ):
        s.text(TX, ty, head, 1.7, "Sans-B", color=col)
        ty = s.para(TX, ty - 2.6, body, 1.55, TXW) - 1.4
    north_arrow(s, X + 150, Y - 4, 3.2)


# ------------------------------------------------------------- PANEL 5 ----
def panel_access(s, X, Y):
    panel_title(s, X, Y, 5, "ACCESS + CIRCULATION",
                f"Site 1:{SCALE_D}. One vehicle gate, one pedestrian gate, both watched by the guard.")
    v = site_view(s, X + SOX, Y + SOY)
    base(v)
    VEH, PED, ACC, EMG = INK, rgb("#3c8d5a"), WIND, ACCENT
    # vehicles
    view_arrow(v, [(21.0, -3.2), (21.0, 7.8)], 0.8, VEH, 2.0)
    view_arrow(v, [(22.0, 3.2), (25.5, 3.2)], 0.4, VEH, 1.4)
    view_arrow(v, [(22.0, 8.7), (25.5, 8.7)], 0.4, VEH, 1.4)
    # pedestrian
    view_arrow(v, [(14.25, -3.2), (14.25, 9.5), (9.0, 10.6)], 0.6, PED, 1.8, dash=[1.6, 0.8])
    view_arrow(v, [(14.25, 9.5), (14.25, 12.3)], 0.6, PED, 1.8, dash=[1.6, 0.8])
    view_arrow(v, [(13.6, 8.4), (11.0, 7.6)], 0.5, PED, 1.4, dash=[1.6, 0.8])
    # accessible route: bay -> ramp -> veranda
    view_arrow(v, [(26.5, 9.0), (27.0, 11.6), (20.0, 11.7), (19.6, 13.4)], 0.6, ACC, 1.8,
               dash=[0.4, 0.8])
    view_arrow(v, [(15.0, 10.3), (18.4, 10.3), (26.2, 10.6)], 0.5, ACC, 1.5, dash=[0.4, 0.8])
    # veranda spine
    v.line(M.BAR_X0 + 0.4, M.GRID_Y["A"] + 1.3, M.BAR_X1 - 0.4, M.GRID_Y["A"] + 1.3, 0.6, PED,
           dash=[1.6, 0.8])
    # emergency egress: both directions along veranda to steps/ramp -> assembly point
    view_arrow(v, [(9.0, M.GRID_Y["A"] + 0.6), (2.0, M.GRID_Y["A"] + 0.6), (1.4, 10.0)], 0.5,
               EMG, 1.5, dash=[2.5, 0.8, 0.6, 0.8])
    view_arrow(v, [(9.5, M.GRID_Y["A"] + 0.6), (16.6, M.GRID_Y["A"] + 0.6)], 0.5, EMG, 1.5,
               dash=[2.5, 0.8, 0.6, 0.8])
    ap = (16.6, 6.8)
    v.circle(*ap, 1.0, "t", fill=rgb("#f6d9d2"), color=EMG)
    v.text(ap[0], ap[1] - 0.35, "AP", 1.6, "Sans-B", anchor="c", color=EMG)
    # fire tender standing
    v.rect(19.0, 0.6, 23.0, 7.4, 0.35, color=EMG, dash=[1.2, 0.6])
    v.text(21.0, 1.4, "FIRE TENDER", 1.2, "Sans-B", anchor="c", color=EMG)
    v.text(21.0, 0.85, "stands here", 1.2, anchor="c", color=EMG)
    # farthest door hose distance (computed)
    d1x = M.to_global(1, (M.UNIT_OPENINGS[0].u0 + M.UNIT_OPENINGS[0].u1) / 2, 0)[0]
    hose = (21.0 - d1x) + (M.BAR_Y0 - 7.4)
    # refuse collection from road
    view_arrow(v, [(26.5, 0.9), (26.5, -2.8)], 0.4, GREY, 1.3)
    TX = X + TXO
    ty = Y - 14
    for kind, col, lab, dash in (("arrow", VEH, "Vehicles: gate → aisle → 3 bays", None),
                                 ("arrow", PED, "Pedestrians: gate → courtyard → veranda", [1.6, 0.8]),
                                 ("arrow", ACC, "Step-free route: bay / courtyard → 1:12 ramp", [0.4, 0.8]),
                                 ("arrow", EMG, "Escape: two directions along the veranda", [2.5, 0.8, 0.6, 0.8]),
                                 ("arrow", GREY, "Refuse lifted out at the road edge", None)):
        legend_item(s, TX, ty, kind, lab, col, 1.55, 0.6, dash)
        ty -= 3.6
    ty -= 1.0
    ty = s.para(TX, ty, "Hierarchy: road → controlled gates (guard sees both) → forecourt → "
                "courtyard → shared veranda → private threshold → unit.", 1.55, TXW) - 1.2
    ty = s.para(TX, ty, f"Farthest entrance door (Unit 1) is about {hose:.0f} m of hose run from the "
                "tender position. AP = fire assembly point in the forecourt, clear of the buildings.",
                1.55, TXW)
    north_arrow(s, X + 150, Y - 4, 3.2)


# ------------------------------------------------------------- PANEL 6 ----
def panel_noise(s, X, Y):
    panel_title(s, X, Y, 6, "NOISE + DUST BUFFERING",
                f"Site 1:{SCALE_D}. Layers from the road inwards (indicative zones).")
    v = site_view(s, X + SOX, Y + SOY)
    # noise bands (before base so footprints sit on top)
    for (y0, y1, col) in ((0, 6.0, rgb("#f3d2c8")), (6.0, 12.4, rgb("#f8e6d9")),
                          (12.4, M.SITE_D, rgb("#eef3e6"))):
        v.rect(0, y0, M.SITE_W, y1, None, fill=col)
    base(v)
    boundary_trees(v, ("S", "N", "E"), r=1.0)
    # hedge line south (west of ped gate)
    for x0, x1 in ((0.3, M.PED_GATE[0] - 0.3), (M.VEH_GATE[1] + 0.3, M.SITE_W - 0.3)):
        v.rect(x0, 0.15, x1, 0.55, "hair", fill=GRASS, color=GRASS_D)
    v.text(29.2, 3.0, "LOUD 0–6 m", 1.4, "Sans-B", anchor="r", color=ACCENT)
    v.text(29.2, 9.0, "MODERATE", 1.4, "Sans-B", anchor="r", color=rgb("#b07a4d"))
    v.text(15.0, 23.7, "QUIET — bedrooms face here", 1.4, "Sans-B", anchor="c", color=rgb("#5d7b47"))
    # road noise source
    for x in (5, 15, 25):
        view_arrow(v, [(x, -3.2), (x, -0.4)], 0.6, ACCENT, 1.6)
    # dust from NE
    for (x0, y0) in ((24.0, 32.0), (29.0, 32.0)):
        view_arrow(v, [(x0, y0), (x0 - 3.8, y0 - 3.8)], 0.8, DUST, 2.0)
    TX = X + TXO
    ty = Y - 14
    for head, body in (
        ("1  FRONT BUFFER", "Hedge + trees along the road edge; solid boundary wall; units set "
                            f"{M.BAR_Y0:.1f} m back from the road boundary."),
        ("2  PAVILION AS BARRIER", "Common room and laundry (busy, daytime) sit on the road side "
                                   "and screen the courtyard."),
        ("3  COURTYARD", "Lawn and trees soften noise and trap dust; the veranda is a second filter."),
        ("4  REAR SANCTUARY", "Bedrooms face the planted north strip, furthest from the road."),
        ("DUST", "Harmattan from NE: dense hedge and trees on N + E boundaries; screened rear "
                 "windows; door-mat thresholds; paving swept to drains."),
    ):
        s.text(TX, ty, head, 1.7, "Sans-B")
        ty = s.para(TX, ty - 2.6, body, 1.55, TXW) - 1.2
    north_arrow(s, X + 150, Y - 4, 3.2)


# ------------------------------------------------------------- PANEL 7 ----
def panel_drainage(s, X, Y):
    panel_title(s, X, Y, 7, "DRAINAGE + RAINWATER",
                f"Site 1:{SCALE_D}. Existing ground ASSUMED to fall 500 mm north → south (2%).")
    v = site_view(s, X + SOX, Y + SOY)
    base(v)
    # contours
    for lv in (0.0, 0.1, 0.2, 0.3, 0.4):
        y = (lv + 0.10) / 0.50 * M.SITE_D
        v.line(0, y, M.SITE_W, y, "f", rgb("#8b6f47"), dash=[2.0, 1.0])
        v.text(M.SITE_W + 0.4, y - 0.3, f"+{lv:.1f}", 1.3, color=rgb("#8b6f47"))
    # roof ridges (bar, hipped)
    x0, y0, x1, y1 = M.roof_bar()
    v.rect(x0, y0, x1, y1, "f", dash=[1, 0.6])
    half = (y1 - y0) / 2
    ym = (y0 + y1) / 2
    for a, b in (((x0, y0), (x0 + half, ym)), ((x0, y1), (x0 + half, ym)),
                 ((x1, y0), (x1 - half, ym)), ((x1, y1), (x1 - half, ym)),
                 ((x0 + half, ym), (x1 - half, ym))):
        v.line(a[0], a[1], b[0], b[1], "f")
    px0, py0, px1, py1 = M.roof_pav()
    v.rect(px0, py0, px1, py1, "f", dash=[1, 0.6])
    ph = (py1 - py0) / 2
    pm = (py0 + py1) / 2
    for a, b in (((px0, py0), (px0 + ph, pm)), ((px0, py1), (px0 + ph, pm)),
                 ((px1, py0), (px1 - ph, pm)), ((px1, py1), (px1 - ph, pm)),
                 ((px0 + ph, pm), (px1 - ph, pm))):
        v.line(a[0], a[1], b[0], b[1], "f")
    # downpipes
    dps = [(x, y0 + 0.1) for x in (M.GRID_X[0], M.GRID_X[2], M.GRID_X[4], M.GRID_X[6])]
    dps += [(x, y1 - 0.1) for x in (M.GRID_X[0], M.GRID_X[2], M.GRID_X[4], M.GRID_X[6])]
    dps += [(px0 + 0.1, py0 + 0.1), (px0 + 0.1, py1 - 0.1)]
    for (x, y) in dps:
        v.circle(x, y, 0.28, "f", fill=WIND, color=WIND)
    # perimeter drains
    v.pline([(M.BAR_X0 - 0.9, M.SITE_D - 0.5), (M.BAR_X0 - 0.9, 0.9)], 0.5, WIND, dash=[1.2, 0.5])
    v.pline([(1.6, M.BAR_Y1 + 0.75), (M.SITE_W - 0.6, M.BAR_Y1 + 0.75)], 0.5, WIND, dash=[1.2, 0.5])
    v.pline([(M.SITE_W - 0.6, M.SITE_D - 0.5), (M.SITE_W - 0.6, 0.3)], 0.5, WIND, dash=[1.2, 0.5])
    v.pline([(1.6, M.PLINTH_Y0 - 0.3), (17.6, M.PLINTH_Y0 - 0.3)], 0.5, WIND, dash=[1.2, 0.5])
    # tank + soakaway
    tx, ty_, tr = M.TANK
    v.circle(tx, ty_, tr, "t", fill=WATER, color=WIND)
    v.text(tx, ty_ - 0.35, "RWT", 1.3, "Sans-B", anchor="c", color=WIND)
    sx, sy, sr = M.SOAKAWAY
    v.circle(sx, sy, sr, "t", fill=WATER, color=WIND)
    v.text(sx - 1.2, sy - 0.35, "SA", 1.3, "Sans-B", anchor="r", color=WIND)
    # outfalls to road drain
    for x in (0.7, M.SITE_W - 0.6):
        view_arrow(v, [(x, 0.3), (x, -1.6)], 0.5, WIND, 1.4)
    # fall arrows
    for x in (6.0, 12.0, 24.0):
        view_arrow(v, [(x, 10.0), (x, 8.0)], 0.35, rgb("#8b6f47"), 1.2)
    v.text(26.5, 7.2, "permeable", 1.3, anchor="c", color=GREY)
    v.text(26.5, 6.3, "grass pavers", 1.3, anchor="c", color=GREY)
    roof_a = (x1 - x0) * (y1 - y0) + (px1 - px0) * (py1 - py0)
    TX = X + TXO
    ty = Y - 14
    vol_lo = roof_a * 1.3 * 0.8
    for head, body in (
        ("ROOF WATER", f"Gutters on all eaves, downpipes ● at veranda columns and corners. "
                       f"Roof catchment ≈ {roof_a:.0f} m²."),
        ("HARVEST", f"10 000 L rainwater tank (RWT) beside the laundry for washing + irrigation. "
                    f"Indicative yield ≈ {vol_lo:.0f} m³/yr (1.3 m rain, 0.8 run-off)."),
        ("SURFACE", "Plinth +0.450 keeps floors well above the yard. Courtyard shaped to fall "
                    "1:100 south; open drains carry water to the road drain."),
        ("OVERFLOW", "Rear drain → soakaway (SA) in NE corner; permeable parking reduces run-off."),
    ):
        s.text(TX, ty, head, 1.7, "Sans-B", color=WIND if head != "SURFACE" else INK)
        ty = s.para(TX, ty - 2.6, body, 1.55, TXW) - 1.2
    north_arrow(s, X + 150, Y - 4, 3.2)


# ------------------------------------------------------------- PANEL 8 ----
def panel_zoning(s, X, Y):
    panel_title(s, X, Y, 8, "ZONING + PRIVACY GRADIENT",
                f"Site 1:{SCALE_D}. Programme placed from public (road) to private (north).")
    v = site_view(s, X + SOX, Y + SOY)
    base(v)
    fp = G.footprints()
    Z = [("PUBLIC", rgb("#d6d6d6")), ("SEMI-PUBLIC", rgb("#f4d9a8")),
         ("SEMI-PRIVATE", rgb("#cfe3c0")), ("PRIVATE", rgb("#a9c7de")), ("SERVICE", rgb("#e3c7e8"))]
    col = dict(Z)
    v.rect(0, 0, M.SITE_W, M.SITE_D, None, fill=rgb("#f7f7f7"))
    v.rect(0, 0, M.SITE_W, 2.0, None, fill=col["PUBLIC"])
    v.shape(fp["aisle"].union(fp["bays"]), "hair", fill=col["SEMI-PUBLIC"])
    v.shape(fp["pavilion"].union(fp["canopy"]), "f", fill=col["SEMI-PUBLIC"])
    v.shape(fp["security"], "f", fill=col["SEMI-PUBLIC"])
    v.rect(13.2, 1.0, 18.0, M.PAV_Y1 + 0.5, None, fill=col["SEMI-PUBLIC"])
    v.rect(M.PAV_X0, M.PAV_GY[2] + 0.2, 18.0, M.PLINTH_Y0, None, fill=col["SEMI-PRIVATE"])
    v.shape(fp["veranda"], "f", fill=col["SEMI-PRIVATE"])
    v.shape(fp["bar"], "f", fill=col["PRIVATE"])
    v.rect(0, M.BAR_Y1, M.SITE_W, M.SITE_D, None, fill=col["SERVICE"])
    v.shape(fp["refuse"], "f", fill=col["SERVICE"])
    # laundry bay in pavilion is service
    v.rect(M.PAV_GX[1], M.PAV_Y0, M.PAV_GX[2], M.PAV_Y1, "f", fill=col["SERVICE"])
    for u in range(1, 7):
        x0, x1 = M.GRID_X[u - 1], M.GRID_X[u]
        v.text((x0 + x1) / 2, 18.5, f"U{u}", 1.8, "Sans-B", anchor="c")
    v.text((M.PAV_X0 + M.PAV_GX[1]) / 2, 3.6, "COMMON", 1.4, "Sans-B", anchor="c")
    v.text((M.PAV_GX[1] + M.PAV_GX[2]) / 2, 3.6, "LDRY", 1.3, "Sans-B", anchor="c")
    v.text(10.0, 10.0, "COURTYARD", 1.5, "Sans-B", anchor="c")
    v.text(21.0, 5.0, "P", 2.4, "Sans-B", anchor="c")
    v.text(16.6, 1.6, "SEC", 1.3, "Sans-B", anchor="c")
    v.rect(0, 0, M.SITE_W, M.SITE_D, "m", dash=[4, 1, 1, 1])
    TX = X + TXO
    ty = Y - 14
    for nm, cc in Z:
        legend_item(s, TX, ty, "box", nm, cc, 1.6, fill=cc)
        ty -= 3.5
    ty -= 1.5
    s.text(TX, ty, "PROGRAMME", 1.7, "Sans-B")
    ty -= 3.0
    a = M.areas()
    prog = [("6 studio units", f"6 x {a['unit_net']:.1f} m² net"),
            ("Common room / lounge", f"{(M.PAV_GX[1]-M.PAV_GX[0]-M.T_EXT)*(M.PAV_GY[1]-M.PAV_GY[0]-M.T_EXT):.1f} m²"),
            ("Shared laundry", f"{(M.PAV_GX[2]-M.PAV_GX[1]-M.T_EXT)*(M.PAV_GY[1]-M.PAV_GY[0]-M.T_EXT):.1f} m²"),
            ("Accessible WC + store", "in pavilion"),
            ("Security post", f"{(M.SEC[2]-M.SEC[0]-2*M.T_EXT)*(M.SEC[3]-M.SEC[1]-2*M.T_EXT):.1f} m² net"),
            ("Courtyard pergola", f"{M.PERGOLA[2]*M.PERGOLA[3]:.1f} m²"),
            ("Bicycle shelter", "6 bikes"),
            ("Parking", "2 + 1 accessible bay"),
            ("Site coverage", f"{a['coverage']*100:.1f}% (target 45–50%)")]
    for n, val in prog:
        s.text(TX, ty, n, 1.55)
        s.text(TX + 46, ty, val, 1.55, "Sans-B", anchor="r")
        s.line(TX, ty - 0.9, TX + 46, ty - 0.9, "hair", LGREY)
        ty -= 2.8
    north_arrow(s, X + 150, Y - 4, 3.2)


# ---------------------------------------------------------------- SHEETS --
def sheet_a01(path):
    s = Sheet(path, dict(number="A-01", title="SITE ANALYSIS I — SUN, HEAT + WIND",
                         subtitle="Climate response for Abuja (tropical savanna): hot season "
                                  "Feb–Apr, wet season Apr–Oct, Harmattan Nov–Mar.",
                         scale="1:400 site · 1:150 section · NTS"))
    s.frame()
    panel_sunpath(s, PX0, PY_TOP)
    panel_heat(s, PX1, PY_TOP)
    panel_shading(s, PX0, PY_BOT)
    panel_wind(s, PX1, PY_BOT)
    s.line(PX1 - 3, 14, PX1 - 3, 283, "hair", LGREY)
    s.line(PX0 - 2, PY_BOT + 6.5, 333, PY_BOT + 6.5, "hair", LGREY)
    y = notes_block(s, [
        "Site: 30.0 x 25.0 m (750 m²), urban Abuja. Road on the SOUTH boundary; neighbouring "
        "plots on the other three sides (assumed for studio consistency).",
        "Sun data are computed for latitude 9.08° N in apparent solar time (local clock time "
        "is about 30 min later).",
        "Strategy: long axis E–W, every window facing N or S, blank E/W end walls, deep "
        "veranda on the south, eaves and hoods on the north.",
        "Wind directions are the regional seasonal pattern; confirm with NiMet data for the "
        "final report.",
    ], title="ASSUMPTIONS + STRATEGY")
    y -= 2
    s.text(s.notes_x0, y, "LEGEND", 1.7, "Sans-B", color=GREY)
    y -= 3.6
    for kind, col, lab in (("line", ACCENT, "High heat exposure (west)"), ("line", SUN, "Morning sun (east)"),
                           ("line", rgb("#7aa25a"), "Shaded long facades (N + S)"),
                           ("arrow", SUN, "Sun direction / ray"), ("arrow", WIND, "SW monsoon breeze"),
                           ("arrow", DUST, "NE Harmattan (dust)")):
        legend_item(s, s.notes_x0, y, kind, lab, col, 1.6, 1.0)
        y -= 3.3
    s.save()


def sheet_a02(path):
    s = Sheet(path, dict(number="A-02", title="SITE ANALYSIS II — ACCESS, NOISE, DRAINAGE + ZONING",
                         subtitle="How people, cars, noise, dust and water move across the site.",
                         scale="1:400"))
    s.frame()
    panel_access(s, PX0, PY_TOP)
    panel_noise(s, PX1, PY_TOP)
    panel_drainage(s, PX0, PY_BOT)
    panel_zoning(s, PX1, PY_BOT)
    s.line(PX1 - 3, 14, PX1 - 3, 283, "hair", LGREY)
    s.line(PX0 - 2, PY_BOT + 6.5, 333, PY_BOT + 6.5, "hair", LGREY)
    notes_block(s, [
        "Circulation hierarchy: public road → gates + guard → forecourt → courtyard → shared "
        "veranda → private threshold → unit.",
        "Universal access: step-free from the accessible bay and the pedestrian gate to every "
        "unit (1:12 ramp, 1500 wide) and to the pavilion (1:20 path).",
        "Fire / egress: every door opens onto a veranda with escape in two directions; fire "
        "tender stands in the forecourt; assembly point (AP) near the gates.",
        "Ground levels and road position are assumptions for the studio (no survey given). "
        "Diagrams share the footprint of the site plan (A-03).",
    ], title="NOTES")
    s.save()


if __name__ == "__main__":
    sheet_a01("out/A-01_site_analysis_1.pdf")
    sheet_a02("out/A-02_site_analysis_2.pdf")
