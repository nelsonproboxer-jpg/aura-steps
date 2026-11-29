"""A-06  Roof plan 1:100 (residential block + pavilion + gatehouse)."""
import math
from shapely.geometry import Polygon, box
import model as M
import geom as G
from cad import (Sheet, View, scale_bar, view_title, notes_block, north_arrow, view_arrow,
                 INK, GREY, LGREY, WIND, white, rgb)

INFO = dict(number="A-06", title="ROOF PLAN",
            subtitle="Hipped roofs, 25° pitch, long-span aluminium sheet. No flat roofs.",
            scale="1:100")
ROOF = rgb("#e9e4dc")
ROOF_D = rgb("#b9ada0")


def hip_planes(x0, y0, x1, y1):
    """Four roof planes of a rectangular hipped roof (equal pitch)."""
    half = (y1 - y0) / 2
    ym = (y0 + y1) / 2
    if x1 - x0 <= y1 - y0:          # pyramid-ish (square)
        cx = (x0 + x1) / 2
        r0, r1 = (cx, ym), (cx, ym)
    else:
        r0, r1 = (x0 + half, ym), (x1 - half, ym)
    return dict(S=Polygon([(x0, y0), (x1, y0), r1, r0]), N=Polygon([(x0, y1), (x1, y1), r1, r0]),
                W=Polygon([(x0, y0), r0, (x0, y1)]), E=Polygon([(x1, y0), r1, (x1, y1)]),
                ridge=(r0, r1))


def draw_hip_roof(v, x0, y0, x1, y1, ridge_vent=True, label=None, wp=None, dps=()):
    P = hip_planes(x0, y0, x1, y1)
    for k in ("S", "N", "W", "E"):
        v.shape(P[k], None, fill=ROOF)
        ang = 90 if k in ("S", "N") else 0           # ribs run down the slope
        v.hatch(P[k], ang, 1.6, "hair", ROOF_D)
        v.shape(P[k], "t")
    r0, r1 = P["ridge"]
    if ridge_vent and r1[0] - r0[0] > 0.5:
        v.rect(r0[0] + 0.3, r0[1] - 0.12, r1[0] - 0.3, r0[1] + 0.12, "f", fill=white)
        v.line(r0[0] + 0.3, r0[1], r1[0] - 0.3, r0[1], "hair", dash=[1.2, 0.6])
    v.line(r0[0], r0[1], r1[0], r1[1], "m")
    for c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        r = r0 if c[0] == x0 else r1
        v.line(c[0], c[1], r[0], r[1], "m")
    # eaves gutter (150 half-round) just inside the eave line
    g = 0.15
    v.rect(x0 + g, y0 + g, x1 - g, y1 - g, "hair", color=GREY)
    v.rect(x0, y0, x1, y1, "h")
    # fall arrows
    ym = (y0 + y1) / 2
    for (ax, ay, bx, by) in (((x0 + x1) / 2, ym - 0.6, (x0 + x1) / 2, y0 + 0.5),
                             ((x0 + x1) / 2, ym + 0.6, (x0 + x1) / 2, y1 - 0.5)):
        view_arrow(v, [(ax, ay), (bx, by)], 0.3, INK, 1.4)
        v.text(ax + 0.25, (ay + by) / 2, f"{M.PITCH:.0f}° FALL", 1.45, "Sans-B")
    if x1 - x0 > y1 - y0:
        half = (y1 - y0) / 2
        for (ax, bx) in ((x0 + half - 0.6, x0 + 0.5), (x1 - half + 0.6, x1 - 0.5)):
            view_arrow(v, [(ax, ym), (bx, ym)], 0.3, INK, 1.4)
    for (x, y) in dps:
        v.circle(x, y, 0.16, "t", fill=white, color=WIND)
        v.circle(x, y, 0.06, None, fill=WIND, color=WIND)
    if label:
        v.text((x0 + x1) / 2, ym + 0.35 if r1[0] - r0[0] > 0.5 else ym + 0.9, label, 2.0, "Sans-B",
               anchor="c")


def build(path):
    s = Sheet(path, INFO)
    s.frame()
    A, B, C = M.GRID_Y["A"], M.GRID_Y["B"], M.GRID_Y["C"]
    v = View(s, 100, ox=21.0, oy=24.0, mx0=0, my0=0)
    rx0, ry0, rx1, ry1 = M.roof_bar()
    # walls below (dashed)
    v.rect(M.BAR_X0, M.BAR_Y0, M.BAR_X1, M.BAR_Y1, None, fill=None)
    dps = [(x, ry0 + 0.3) for x in (M.GRID_X[0], M.GRID_X[2], M.GRID_X[4], M.GRID_X[6])] + \
          [(x, ry1 - 0.3) for x in (M.GRID_X[0], M.GRID_X[2], M.GRID_X[4], M.GRID_X[6])]
    draw_hip_roof(v, rx0, ry0, rx1, ry1, label="RESIDENTIAL BLOCK", dps=dps)
    # walls + columns below, dashed
    v.rect(M.BAR_X0, M.BAR_Y0, M.BAR_X1, M.BAR_Y1, "f", dash=[1.4, 0.9])
    for x in M.GRID_X:
        v.line(x, M.BAR_Y0, x, M.BAR_Y1, "hair", dash=[1.4, 0.9])
        v.rect(x - M.COL / 2, A - M.COL / 2, x + M.COL / 2, A + M.COL / 2, "hair", dash=[0.8, 0.5])
    v.text(M.GRID_X[3], A + 0.05, "veranda column line (below)", 1.3, anchor="c", color=GREY)
    # grids + dims
    top, bot = ry1 + 2.0, ry0 - 2.0
    left, right = rx0 - 1.3, rx1 + 1.3
    for k, x in enumerate(M.GRID_X):
        v.grid_line(x, bot + 0.3, x, top - 0.3)
        v.grid_bubble(x, top, str(k + 1)); v.grid_bubble(x, bot, str(k + 1))
    for y, lab in ((A, "A"), (B, "B"), (C, "C")):
        v.grid_line(left + 0.3, y, right - 0.3, y)
        v.grid_bubble(left, y, lab); v.grid_bubble(right, y, lab)
    half = (ry1 - ry0) / 2
    yr = (ry0 + ry1) / 2
    v.dim_chain([M.GRID_X[0], rx0 + half, rx1 - half, M.GRID_X[-1]], ry1 + 0.55, "x")
    v.dim_chain([rx0, M.BAR_X0, M.BAR_X1, rx1], ry1 + 1.05, "x")
    v.dim_chain([A, yr, C], rx0 - 0.45, "y")
    v.dim_chain([ry0, ry1], rx0 - 0.95, "y", ext_from=rx0 - 0.05)
    v.dim_chain(M.GRID_X, ry0 - 0.6, "x", side=-1)
    # section marks
    v.section_mark(M.SEC_A_X, top + 0.25, M.SEC_A_X, bot - 0.25, "A", "A-07", look=-1, size=2.4)
    v.section_mark(right + 0.75, M.SEC_B_Y, left - 0.75, M.SEC_B_Y, "B", "A-07", look=-1, size=2.4)
    zr = M.ridge_level_bar() + M.ROOF_T
    v.level((rx0 + rx1) / 2 + 3.2, (ry0 + ry1) / 2 - 0.55, f"RIDGE +{zr:.3f}")
    v.level(rx0 + 0.9, ry0 + 0.6, f"EAVE +{M.LV_WALLPLATE - M.EAVE * M.TAN:.3f}", note="underside")
    view_title(s, 22, 111.0, "ROOF PLAN — RESIDENTIAL BLOCK", None, num=1, size=3.0)
    s.text(31.5, 106.7, "SCALE 1:100", 1.9)

    # pavilion + gatehouse + bike shelter
    pv = View(s, 100, ox=11.0, oy=10.5, mx0=0, my0=0)
    px0, py0, px1, py1 = M.roof_pav()
    draw_hip_roof(pv, px0, py0, px1, py1, label="PAVILION",
                  dps=[(px0 + 0.3, py0 + 0.3), (px0 + 0.3, py1 - 0.3)])
    sx0, sy0, sx1, sy1 = M.SEC
    e = 0.45
    draw_hip_roof(pv, sx0 - e, sy0 - e, sx1 + e, sy1 + e, ridge_vent=False, dps=[(sx0 - e + 0.3, sy1 + e - 0.3)])
    pv.text((sx0 + sx1) / 2, sy1 + e + 0.35, "SECURITY", 1.6, "Sans-B", anchor="c")
    bx0, by0, bx1, by1 = M.BIKES
    pv.rect(bx0 - 0.1, by0 - 0.1, bx1 + 0.1, by1 + 0.1, "t", fill=rgb("#eef2f4"))
    pv.hatch(box(bx0 - 0.1, by0 - 0.1, bx1 + 0.1, by1 + 0.1), 0, 1.2, "hair", GREY)
    view_arrow(pv, [((bx0 + bx1) / 2, by1 - 0.3), ((bx0 + bx1) / 2, by0 + 0.3)], 0.3, INK, 1.3)
    pv.text((bx0 + bx1) / 2 + 0.2, (by0 + by1) / 2, "10°", 1.4, "Sans-B")
    pv.text((bx0 + bx1) / 2, by1 + 0.35, "BIKE SHELTER", 1.4, "Sans-B", anchor="c")
    pv.text((bx0 + bx1) / 2, by0 - 0.55, "polycarbonate mono-pitch", 1.2, anchor="c", color=GREY)
    hp = (py1 - py0) / 2
    pv.dim_chain([M.PAV_GX[0], px0 + hp, px1 - hp, M.PAV_GX[-1]], py0 - 0.45, "x", side=-1)
    pv.dim_chain([px0, px1], py1 + 0.45, "x", ext_from=py1 + 0.05)
    pv.dim_chain([py0, py1], px0 - 0.5, "y", ext_from=px0 - 0.05)
    zp = M.LV_PAV + 3.150 + (M.PAV_GY[2] + M.COL / 2 - M.PAV_Y0) / 2 * M.TAN + M.ROOF_T
    pv.level((px0 + px1) / 2 + 1.6, (py0 + py1) / 2 - 0.55, f"RIDGE +{zp:.3f}")
    view_title(s, 22, 101.0, "ROOF PLAN — PAVILION, GATEHOUSE, BIKE SHELTER", None, num=2, size=3.0)
    s.text(31.5, 96.7, "SCALE 1:100", 1.9)

    # roof build-up note block (right of pavilion)
    RX = 214
    ty = 97
    s.text(RX, ty, "ROOF BUILD-UP (top down)", 2.4, "Sans-B")
    s.line(RX, ty - 1.2, RX + 118, ty - 1.2, "m")
    ty -= 4.6
    for t in ("0.55 mm long-span aluminium roofing sheet (terracotta finish), self-drilling fixings",
              "50 x 75 hardwood purlins at 900 c/c",
              "Reflective foil insulation (double-sided) draped over rafters",
              "Timber Fink trusses at 1200 c/c on 225 RC ring beam (+3.600), "
              "strapped down with galvanised straps",
              "Ventilated roof space: eaves soffit vents + continuous ridge vent",
              "Ceiling: PVC panels on battens at +3.450 (2.40 m over bathrooms)",
              "Gutters: 150 PVC half-round on all eaves; 100 PVC downpipes ● to perimeter drains "
              "and the rainwater tank"):
        s.text(RX, ty, "–", 1.8, "Sans-B")
        ty = s.para(RX + 3, ty, t, 1.8, 115) - 0.9
    scale_bar(s, RX, 14.5, 100, 10, 1, label=False)
    s.text(RX, 20.5, "SCALE 1:100", 1.7, "Sans-B")
    notes_block(s, [
        "All roofs are hipped at 25°, so no gable walls are exposed to the sun and every elevation "
        "gets the same 600 overhang.",
        "One ridge runs east–west over the block; the hipped ends shade the blank east and west "
        "walls.",
        "Rain falls to eaves on all four sides; downpipes sit on the veranda columns (grids 1, 3, "
        "5, 7) and the rear wall, matching the drainage plan on A-02.",
        "Light roof (aluminium on timber) keeps loads low; trusses bear on the RC ring beam that "
        "ties the frame together.",
    ], title="NOTES")
    north_arrow(s, s.notes_x0 + s.notes_w - 6, s.notes_bottom + 8, 4.5)
    s.save()


if __name__ == "__main__":
    build("out/A-06_roof_plan.pdf")
