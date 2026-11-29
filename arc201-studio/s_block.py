"""A-05  Ground floor plan of block 1:100 + amenity pavilion / gatehouse 1:100."""
from shapely.geometry import box
import model as M
import geom as G
import geom_site as GS
from cad import (Sheet, View, scale_bar, view_title, notes_block, north_arrow, view_arrow,
                 INK, GREY, LGREY, PAVE, PAVE_D, WIND, white, rgb)

INFO = dict(number="A-05", title="GROUND FLOOR PLAN — BLOCK + AMENITIES",
            subtitle="Six studios on one structural grid; Unit 6 is the accessible variant.",
            scale="1:100")


def build(path):
    s = Sheet(path, INFO)
    s.frame()
    A, B, C = M.GRID_Y["A"], M.GRID_Y["B"], M.GRID_Y["C"]
    h = M.T_EXT / 2
    v = View(s, 100, ox=21.0, oy=34.0, mx0=0, my0=0)

    # ------------------------------------------------ BLOCK PLAN ----
    # rear apron + ground hints
    v.rect(M.BAR_X0, M.BAR_Y1, M.BAR_X1, M.BAR_Y1 + 0.6, "xf", fill=rgb("#ecebe6"))
    G.draw_bar_plan(v, 100, detail=False)
    # steps + ramp (same drawing routine as site plan)
    for x0, x1 in M.STEPS:
        for k in range(3):
            v.line(x0, M.PLINTH_Y0 - k * M.TREAD, x1, M.PLINTH_Y0 - k * M.TREAD, "t")
        v.rect(x0, M.PLINTH_Y0 - M.STEP_PROJ, x1, M.PLINTH_Y0, "t")
        view_arrow(v, [((x0 + x1) / 2, M.PLINTH_Y0 - M.STEP_PROJ + 0.08),
                       ((x0 + x1) / 2, M.PLINTH_Y0 - 0.05)], 0.18, INK, 1.0)
        v.text((x0 + x1) / 2, M.PLINTH_Y0 - M.STEP_PROJ - 0.38, "3 RISERS UP", 1.3, anchor="c")
    fp = G.footprints()
    v.shape(fp["ramp"], "t", fill=rgb("#efece4"))
    for xx in (M.RAMP_TOP_LANDING[1], M.RAMP_RUN[1]):
        v.line(xx, M.RAMP_Y0, xx, M.RAMP_Y1, "t")
    for yy in (M.RAMP_Y0 + 0.05, M.RAMP_Y1 - 0.05):
        v.line(M.RAMP_TOP_LANDING[0], yy, M.RAMP_BOT_LANDING[1] - 0.3, yy, "f", dash=[2, 0.6])
    ym = (M.RAMP_Y0 + M.RAMP_Y1) / 2
    view_arrow(v, [(M.RAMP_RUN[1] - 0.2, ym), (M.RAMP_RUN[0] + 0.2, ym)], 0.25, INK, 1.4)
    v.text((M.RAMP_RUN[0] + M.RAMP_RUN[1]) / 2, ym + 0.22, "RAMP 1:12 UP · handrails both sides",
           1.45, "Sans-B", anchor="c")
    v.rect(*M.roof_bar(), "f", dash=[2.2, 1.0])

    # unit + room labels
    for u in range(1, M.N_UNITS + 1):
        x, y = M.to_global(u, 2.1, -0.45)
        v.text(x, y, f"STUDIO {u}", 1.9, "Sans-B", anchor="c")
        v.text(x, y - 0.40, "ACCESSIBLE" if u == M.ACCESSIBLE_UNIT else
               ("standard" if u % 2 else "mirrored"), 1.35, "Sans-B" if u == 6 else "Sans",
               anchor="c", color=WIND if u == 6 else GREY)
    for u in (1, M.ACCESSIBLE_UNIT):
        sp = M.unit_spec(u)
        for (uu, vv, t) in ((1.55, 3.35, "LIVING"), (0.75, 5.05, "SLEEP"),
                            (3.25, sp.bath_v0 + (0.30 if sp.accessible else 1.0), "BATH"), (2.9, 1.25, "KITCHEN")):
            x, y = M.to_global(u, uu, vv)
            v.text(x, y, t, 1.35, "Sans-B", anchor="c", color=GREY)
    v.text((M.BAR_X0 + M.BAR_X1) / 2, A + 0.55, "SHARED VERANDA / WALKWAY — escape in both directions",
           1.6, "Sans-B", anchor="c")

    # grids
    top, bot = M.BAR_Y1 + 2.05, M.RAMP_Y0 - 2.15
    left, right = M.BAR_X0 - 1.35, M.BAR_X1 + 1.35
    for k, x in enumerate(M.GRID_X):
        v.grid_line(x, bot + 0.3, x, top - 0.3)
        v.grid_bubble(x, top, str(k + 1)); v.grid_bubble(x, bot, str(k + 1))
    for y, lab in ((A, "A"), (B, "B"), (C, "C")):
        v.grid_line(left + 0.3, y, right - 0.3, y)
        v.grid_bubble(left, y, lab); v.grid_bubble(right, y, lab)

    # dimensions (all whole millimetres)
    v.dim_chain(M.GRID_X, M.BAR_Y1 + 1.35, "x")
    v.dim_chain([M.BAR_X0, M.BAR_X1], M.BAR_Y1 + 0.95, "x", ext_from=M.BAR_Y1 + 0.62)
    st = [M.STEPS[0][0], M.STEPS[0][1], M.STEPS[1][0], M.STEPS[1][1], M.RAMP_TOP_LANDING[0],
          M.RAMP_RUN[0], M.RAMP_RUN[1], M.RAMP_BOT_LANDING[1]]
    v.dim_chain(st, M.RAMP_Y0 - 0.7, "x", ext_from=M.RAMP_Y0 - 0.05, side=-1)
    v.dim_chain(M.GRID_X, M.RAMP_Y0 - 1.25, "x", side=-1)
    v.dim_chain([M.RAMP_Y0, M.PLINTH_Y0, M.BAR_Y0, B + h, C - h, M.BAR_Y1], M.BAR_X0 - 0.55, "y",
                ext_from=M.BAR_X0 - 0.05)
    v.dim_chain([A, B, C], M.BAR_X1 + 0.65, "y", side=-1)

    # levels
    v.level(*M.to_global(2, 2.4, 1.0), "FFL +0.450")
    v.level(*M.to_global(5, 2.4, 1.0), "FFL +0.450")
    v.level(M.GRID_X[2] + 0.5, A + 1.25, "+0.450", note="veranda")
    v.level(M.GRID_X[1] + 0.3, M.PLINTH_Y0 - 1.0, "±0.000", note="courtyard")

    # section marks
    v.section_mark(M.SEC_A_X, top + 0.25, M.SEC_A_X, bot - 0.25, "A", "A-07", look=-1, size=2.4)
    v.section_mark(right + 0.75, M.SEC_B_Y, left - 0.75, M.SEC_B_Y, "B", "A-07", look=-1, size=2.4)

    view_title(s, 22, 108.0, "GROUND FLOOR PLAN — RESIDENTIAL BLOCK", None, num=1, size=3.0)
    s.text(31.5, 103.7, "SCALE 1:100", 1.9)

    # ------------------------------------------------ PAVILION + GATEHOUSE ----
    pv = View(s, 100, ox=21.0 - 10.0, oy=7.5, mx0=0.0, my0=0.0)
    pv.c.saveState()
    clipb = box(1.0, 0.45, 18.9, 8.2)
    pv.clip_shape(clipb)
    GS.draw_pavilion(pv)
    GS.draw_security(pv)
    bx0, by0, bx1, by1 = M.BIKES
    pv.rect(bx0, by0, bx1, by1, "f", dash=[2.2, 1.0])
    for k in range(3):
        pv.line(bx0 + 0.45 + k * 0.75, by0 + 0.35, bx0 + 0.45 + k * 0.75, by1 - 0.35, "m")
    pv.text((bx0 + bx1) / 2, by1 + 0.25, "BICYCLES (6)", 1.3, "Sans-B", anchor="c")
    pv.rect(*M.roof_pav(), "f", dash=[2.2, 1.0])
    pv.c.restoreState()
    gx, gy = M.PAV_GX, M.PAV_GY
    pv.dim_chain(gx, gy[2] + 0.75, "x")
    pv.dim_chain([gy[0], gy[1], gy[2]], gx[0] - 0.75, "y")
    pv.dim_chain([M.SEC[0], M.SEC[2]], M.SEC[3] + 0.4, "x", ext_from=M.SEC[3] + 0.05)
    pv.dim_chain([M.SEC[1], M.SEC[3]], M.SEC[2] + 0.45, "y", ext_from=M.SEC[2] + 0.05, side=-1)
    for k, x in enumerate(gx):
        pv.grid_line(x, gy[2] + 0.35, x, gy[2] + 1.05)
    pv.level(4.3, 6.55, f"+{M.LV_PAV:.3f}", note="canopy")
    pv.level(3.0, 3.0, f"+{M.LV_PAV:.3f}")
    pv.text(7.7, gy[2] + 0.25, "CANOPY — opens to courtyard", 1.4, "Sans-B", anchor="c")
    view_title(s, 22, 97.0, "AMENITY PAVILION + GATEHOUSE", None, num=2, size=3.0)
    s.text(31.5, 92.7, "SCALE 1:100  ·  common room, laundry, accessible WC, store; security post; bicycles",
           1.9)

    # ------------------------------------------------ schedule ----
    RX = 214
    ty = 96
    s.text(RX, ty, "ACCOMMODATION SCHEDULE", 2.4, "Sans-B")
    s.line(RX, ty - 1.2, RX + 118, ty - 1.2, "m")
    rooms = GS.pav_rooms()
    a = M.areas()
    sp6 = M.unit_spec(6)
    rows = [("6 studio units (net internal each)", f"{a['unit_net']:.2f} m²"),
            ("   bathroom — standard / Unit 6", f"{M.BATH_W*M.BATH_D:.2f} / {M.BATH_W*(M.IB-sp6.bath_v0):.2f} m²"),
            ("   veranda threshold per unit", f"{a['veranda']:.2f} m²"),
            ("Common room / lounge", f"{rooms['common'].area:.2f} m²"),
            ("Shared laundry (2 washers + dryer)", f"{rooms['laundry'].area:.2f} m²"),
            ("Accessible WC", f"{rooms['wc'].area:.2f} m²"),
            ("Cleaner's store", f"{rooms['store'].area:.2f} m²"),
            ("Security post (net)", f"{(M.SEC[2]-M.SEC[0]-2*M.T_EXT)*(M.SEC[3]-M.SEC[1]-2*M.T_EXT):.2f} m²"),
            ("Residential block gross (incl. veranda)", f"{a['bar'] + a['veranda_all']:.2f} m²"),
            ("Pavilion gross (incl. canopy)", f"{a['pavilion'] + a['pav_canopy']:.2f} m²")]
    yy = ty - 4.6
    for n, val in rows:
        s.text(RX, yy, n, 1.85)
        s.text(RX + 118, yy, val, 1.85, "Sans-B", anchor="r")
        s.line(RX, yy - 0.9, RX + 118, yy - 0.9, "hair", LGREY)
        yy -= 3.15
    yy -= 3
    s.text(RX, yy, "STRUCTURE", 2.4, "Sans-B")
    s.line(RX, yy - 1.2, RX + 118, yy - 1.2, "m")
    yy -= 4.6
    for t in ("RC frame: 225x225 columns at every grid crossing (black), 4200 bays; ring beam "
              "225 deep at +3.600 carries the roof trusses.",
              "Infill: 225 sandcrete block (external + party walls), 150 block partitions; "
              "party walls up to the roof for fire separation.",
              "Strip footings 675 x 225 at -0.900 under all walls, ground beams, 150 oversite slab "
              "on compacted hardcore + DPM. Load path: roof → trusses → ring beam → columns + walls "
              "→ footings."):
        yy = s.para(RX, yy, t, 1.75, 118) - 1.2
    scale_bar(s, RX, 14.5, 100, 10, 1, label=False)
    s.text(RX, 20.5, "SCALE 1:100", 1.7, "Sans-B")

    notes_block(s, [
        "One 4200 grid and three column lines (A veranda, B front wall, C rear wall) repeat six "
        "times, so every unit is built the same way.",
        "Units alternate standard / mirrored so kitchens and bathrooms meet across grids 2, 4 "
        "and 6: three plumbing stacks instead of six.",
        "Every entrance opens onto the 2400 shaded veranda. Escape runs both ways along it: west "
        "steps, central steps and the ramp at the east.",
        "Step-free: 1:12 ramp (rise 450, run 5400) with landings at both ends, from the accessible "
        "bay; 1:20 graded approach to the pavilion (+0.150).",
        "Pavilion: blank west wall (afternoon sun), high-level windows to the road side (noise), "
        "fully glazed sliding doors to the courtyard.",
        "Unit 6 (accessible): bathroom lengthened to 2700 for a Ø1500 turning circle, WC with "
        "grab rails beside the 900 sliding door, 1200 bed for side transfer; nearest the ramp.",
        "Furniture shown for every unit; see A-04 for the 1:50 furnished plan, dimensions and "
        "door/window schedule.",
    ], title="NOTES")
    north_arrow(s, s.notes_x0 + s.notes_w - 6, s.notes_bottom + 8, 4.5)
    s.save()


if __name__ == "__main__":
    build("out/A-05_block_plan.pdf")
