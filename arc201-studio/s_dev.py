"""D-01 Massing development + options;  D-02 Unit typology."""
import os
from shapely.geometry import box
import model as M
import geom as G
from s_cases import photo
from cad import (Sheet, View, INK, GREY, LGREY, ACCENT, WIND, PAVE, white, rgb, north_arrow,
                 scale_bar, paper_arrow)

R = os.path.join(os.path.dirname(__file__), "out", "renders")
GOOD, BAD = rgb("#3c7d4f"), rgb("#b5452b")


def d01(path):
    s = Sheet(path, dict(number="D-01", title="MASSING DEVELOPMENT + OPTIONS CONSIDERED",
                         subtitle="Six steps from empty plot to final scheme (clay model, 21 Dec "
                                  "15:00 shadows), and the layouts that were rejected.",
                         scale="NTS"))
    s.frame()
    steps = [
        ("SITE + SETBACKS", "750 m² plot, road on the south. Building zone kept 2.4 m off the "
                            "side and rear boundaries; front zone left for gates and parking."),
        ("ONE BAR, LONG AXIS E–W", "All studios in one row along the north. Long faces look north "
                                   "and south; only the short ends meet the low east/west sun."),
        ("SIX REPEATABLE BAYS", "One 4.2 m bay x 6 on a raised plinth. Units mirror in pairs, so "
                                "wet cores (blue) meet on three shared walls."),
        ("VERANDA + HIPPED ROOF", "A 2.4 m veranda on columns and one 25° hipped roof shade the "
                                  "south glazing and both blank ends."),
        ("PAVILION + GATEHOUSE", "Common room and laundry on the road side, security between the "
                                 "gates: a buffer that encloses the courtyard."),
        ("FINAL SCHEME", "Courtyard, pergola, shade trees, paths, ramp and boundary planting complete "
                         "the climate strategy."),
    ]
    W_, H_ = 101.0, 67.3
    for k, (t, body) in enumerate(steps):
        col, row = k % 3, k // 3
        x = 19 + col * (W_ + 4.5)
        y = 203 - row * (H_ + 22)
        photo(s, os.path.join(R, f"massing_{k + 1}.jpg"), x, y, W_, H_, border=True)
        s.c.setFillColor(INK)
        s.c.circle(x + 3.2, y + H_ - 3.6, 2.4, stroke=0, fill=1)
        s.text(x + 3.2, y + H_ - 4.4, str(k + 1), 2.3, "Sans-B", anchor="c", color=white)
        s.text(x, y - 4.2, t, 2.4, "Sans-B")
        s.para(x, y - 7.6, body, 1.8, W_)
    # ---------------- options considered (1:600 schematic plans)
    s.text(19, 99, "OPTIONS CONSIDERED", 3.0, "Sans-B")
    s.line(19, 97.4, 331, 97.4, "m")
    opts = [
        ("A  TWO FACING BARS", BAD, "rejected",
         "3 + 3 studios facing each other across a courtyard. Courtyard only about 4 m deep "
         "between verandas, and no room left for the gate, parking or a common room."),
        ("B  U-SHAPED COURTYARD", BAD, "rejected",
         "Studios on three sides. The east and west wings face low morning and afternoon "
         "sun; inner corner units lose cross-ventilation."),
        ("C  BAR + ROAD-SIDE PAVILION", GOOD, "chosen",
         "All six studios face north/south with cross-ventilation; the pavilion buffers road "
         "noise and dust; parking and gates stay at the front."),
    ]
    for k, (t, col, verdict, body) in enumerate(opts):
        X = 19 + k * 106
        v = View(s, 600, ox=X + 2, oy=40, mx0=0, my0=0)
        v.rect(0, 0, M.SITE_W, M.SITE_D, "t", fill=rgb("#eef2e8"), dash=[2, 0.8])
        v.rect(-1, -2.5, M.SITE_W + 1, -0.3, None, fill=rgb("#e2e2e2"))
        if k == 0:
            v.rect(2.4, 17.5, 15.0, 24.0, "f", fill=rgb("#cfcfcf"))
            v.rect(2.4, 15.3, 15.0, 17.5, "hair", fill=PAVE)
            v.rect(2.4, 4.0, 15.0, 10.5, "f", fill=rgb("#cfcfcf"))
            v.rect(2.4, 10.5, 15.0, 12.7, "hair", fill=PAVE)
            v.rect(2.4, 12.7, 15.0, 15.3, None, fill=rgb("#bfd6a6"))
            v.text(8.7, 13.4, "~4 m", 1.5, "Sans-B", anchor="c", color=BAD)
            v.rect(17.0, 4.0, 27.6, 24.0, "hair", fill=rgb("#f6f6f6"), dash=[1, 0.6])
            v.text(22.3, 14.0, "?", 3.0, "Sans-B", anchor="c", color=BAD)
        elif k == 1:
            v.rect(2.4, 17.5, 27.6, 24.0, "f", fill=rgb("#cfcfcf"))
            v.rect(2.4, 6.0, 8.8, 17.5, "f", fill=rgb("#cfcfcf"))
            v.rect(21.2, 6.0, 27.6, 17.5, "f", fill=rgb("#cfcfcf"))
            v.rect(8.8, 6.0, 21.2, 17.5, None, fill=rgb("#bfd6a6"))
            for (x0, y0) in ((1.6, 12.0), (28.4, 12.0)):
                v.circle(x0, y0, 1.1, None, fill=BAD)
            v.text(5.6, 3.6, "W sun", 1.5, "Sans-B", anchor="c", color=BAD)
            v.text(24.4, 3.6, "E sun", 1.5, "Sans-B", anchor="c", color=BAD)
        else:
            fp = G.footprints()
            for kk in ("veranda", "canopy", "aisle", "bays", "pergola"):
                v.shape(fp[kk], "hair", fill=rgb("#f1f1f1"))
            for kk in ("bar", "pavilion", "security"):
                v.shape(fp[kk], "f", fill=rgb("#cfcfcf"))
            v.rect(2.4, 7.6, 18.0, 12.4, None, fill=rgb("#bfd6a6"))
            v.text(10.2, 9.6, "courtyard", 1.5, "Sans-B", anchor="c", color=GOOD)
        s.text(X + 56, 76, t, 2.2, "Sans-B")
        s.rect(X + 56, 69.5, s.tw(verdict, 1.9, "Sans-B") + 3, 3.8, pen=None, fill=col)
        s.text(X + 57.5, 70.6, verdict.upper(), 1.9, "Sans-B", color=white)
        s.para(X + 56, 65.5, body, 1.75, 46)
    s.text(19, 34.5, "Schematic plans of the same 30 x 25 m plot, about 1:600.", 1.7, "Sans-I", color=GREY)
    y = s.notes_top - 4.2
    s.text(s.notes_x0, y, "NOTES", 1.7, "Sans-B", color=GREY)
    y -= 3.6
    for t in ("Massing steps 1–5 are simple clay models; step 6 is the full project model in "
              "clay, the same model used for every drawing and perspective.",
              "Shadows are cast by the computed Abuja sun for 21 December, 15:00.",
              "Orange marks what each step adds; blue marks the wet cores.",
              "Option C was developed because it is the only layout where every studio faces "
              "north/south and the front zone still takes the gates, parking and pavilion."):
        y = s.para(s.notes_x0, y, t, 1.65, s.notes_w) - 1.0
    s.save()


def d02(path):
    s = Sheet(path, dict(number="D-02", title="UNIT TYPOLOGY",
                         subtitle="One structural bay, three plan types: standard, mirrored and "
                                  "accessible.", scale="1:75 (plans) · NTS (axonometric)"))
    s.frame()
    types = [(3, "TYPE A — STANDARD", "Units 1, 3, 5", "wet core on the east party wall"),
             (4, "TYPE A' — MIRRORED", "Units 2, 4", "wet core on the west party wall; shares a "
                                                       "plumbing wall with Type A"),
             (6, "TYPE B — ACCESSIBLE", "Unit 6", "mirrored; bathroom 2.70 m long for a Ø1500 "
                                                  "turning circle; 1200 bed; nearest the ramp")]
    for k, (i, t, units, note) in enumerate(types):
        gx0, gx1 = M.GRID_X[i - 1], M.GRID_X[i]
        cx0, cx1 = gx0 - 0.25, gx1 + 0.25
        cy0, cy1 = M.PLINTH_Y0 - 0.15, M.BAR_Y1 + 0.15
        X = 22 + k * 71
        v = View(s, 75, ox=X, oy=118, mx0=cx0, my0=cy0)
        clip = box(cx0, cy0, cx1, cy1)
        G.draw_bar_plan(v, 75, clip=clip, detail=True, hatch_walls=False)
        v.dim_chain([gx0, gx1], cy1 + 0.45, "x", size=1.6)
        v.dim_chain([M.PLINTH_Y0, M.GRID_Y["B"], M.GRID_Y["C"]], cx0 - 0.35, "y", size=1.6)
        s.text(X, 108.5, t, 2.6, "Sans-B")
        s.text(X, 104.6, units, 2.0, "Sans-B", color=ACCENT)
        s.para(X, 101.0, note, 1.8, 62)
    s.text(19, 274.0, "", 1)
    # cutaway axon
    photo(s, os.path.join(R, "cutaway.jpg"), 233, 172, 98, 98, border=False)
    s.text(233, 276.5, "CUTAWAY — TYPE A, cut at 2.3 m", 2.5, "Sans-B")
    s.text(233, 168.5, "Same model as A-04 and A-10: veranda threshold, day zone, storage divider,", 1.7,
           color=GREY)
    s.text(233, 165.6, "sleeping zone and wet-room bath behind.", 1.7, color=GREY)
    # block key: types along the row
    kv = View(s, 300, ox=236, oy=119, mx0=M.BAR_X0, my0=M.PLINTH_Y0)
    kv.rect(M.BAR_X0, M.PLINTH_Y0, M.BAR_X1, M.BAR_Y0, "xf", fill=PAVE)
    lab = {1: "A", 2: "A'", 3: "A", 4: "A'", 5: "A", 6: "B"}
    for u in range(1, 7):
        x0, x1 = M.GRID_X[u - 1], M.GRID_X[u]
        f = rgb("#e9c9b8") if u == 6 else (rgb("#dcdcdc") if u % 2 == 0 else white)
        kv.rect(x0, M.GRID_Y["B"], x1, M.GRID_Y["C"], "f", fill=f)
        kv.text((x0 + x1) / 2, M.GRID_Y["B"] + 3.6, lab[u], 2.4, "Sans-B", anchor="c")
        kv.text((x0 + x1) / 2, M.GRID_Y["B"] + 1.5, f"U{u}", 1.5, anchor="c", color=GREY)
    for g in (M.GRID_X[1], M.GRID_X[3], M.GRID_X[5]):
        kv.rect(g - 0.9, M.GRID_Y["C"] - 3.0, g + 0.9, M.GRID_Y["C"] - 0.3, "hair", fill=rgb("#9cc3cf"))
    s.text(233, 160.5, "HOW THE TYPES COMBINE  (1:300)", 2.4, "Sans-B")
    s.line(233, 159.3, 331, 159.3, "m")
    s.para(233, 114.5, "Blue: the three shared wet-core walls (grids 2, 4, 6). Type B sits at the "
           "east end, beside the ramp and the accessible parking bay.", 1.75, 98, color=GREY)
    scale_bar(s, 233, 100, 75, 4, 1, label=False)
    s.text(233, 106.5, "SCALE 1:75 (plans)", 1.8, "Sans-B")
    north_arrow(s, 325, 103, 3.6)
    # schedule + constants (bottom band, under the plans)
    a = M.areas()
    sp6 = M.unit_spec(6)
    y = 92
    s.text(19, y, "TYPE SCHEDULE", 2.6, "Sans-B")
    s.line(19, y - 1.2, 115, y - 1.2, "m")
    y -= 5.5
    xs = (19, 76, 89, 102)
    for xx, t in zip(xs, ("", "A", "A'", "B")):
        s.text(xx, y, t, 2.0, "Sans-B", color=GREY)
    y -= 4.0
    rows = [("Number of units", "3", "2", "1"),
            ("Net internal area (m²)", f"{a['unit_net']:.1f}", f"{a['unit_net']:.1f}", f"{a['unit_net']:.1f}"),
            ("Bathroom (m²)", f"{M.BATH_W*M.BATH_D:.1f}", f"{M.BATH_W*M.BATH_D:.1f}",
             f"{M.BATH_W*(M.IB - sp6.bath_v0):.1f}"),
            ("Bed width (mm)", "1350", "1350", "1200"),
            ("Bath door, sliding (mm)", "800", "800", "900"),
            ("Veranda threshold (m²)", f"{a['veranda']:.1f}", f"{a['veranda']:.1f}", f"{a['veranda']:.1f}"),
            ("Wet core on party wall", "east", "west", "west")]
    for r in rows:
        s.text(xs[0], y, r[0], 2.0)
        for xx, t in zip(xs[1:], r[1:]):
            s.text(xx, y, t, 2.0, "Sans-B")
        s.line(19, y - 1.1, 115, y - 1.1, "hair", LGREY)
        y -= 4.0
    y = 92
    X2 = 125
    s.text(X2, y, "WHAT STAYS THE SAME IN EVERY TYPE", 2.6, "Sans-B")
    s.line(X2, y - 1.2, 225, y - 1.2, "m")
    y -= 6
    for t in ("Structural bay 4.2 x 7.5 m: columns, beams, roof and plinth.",
              "Front: W1 1800 window + D1 900 door with louvred fanlight.",
              "Rear: W2 1500 window with 600 hood + W3 high louvre.",
              "2400 kitchenette, storage divider, desk under W1.",
              "Every unit opens onto the shared veranda; step-free from the ramp.",
              "Same finishes: porcelain floor, rendered walls, PVC ceiling at 3.0 m."):
        s.text(X2, y, "–", 2.0, "Sans-B")
        y = s.para(X2 + 3, y, t, 2.0, 97) - 1.2
    s.para(19, 22, "Plans are cut from the same block plan as A-05 (1:100) and A-04 (1:50); "
           "dimensions in mm.", 1.7, 200, color=GREY)
    y = s.notes_top - 4.2
    s.text(s.notes_x0, y, "WHY ONE BAY, THREE TYPES", 1.7, "Sans-B", color=GREY)
    y -= 3.6
    for t in ("A prototype for mass housing must repeat: one bay, one set of components, one "
              "construction sequence.",
              "Mirroring pairs the plumbing: three wet-core walls serve six units, which cuts "
              "pipework and inspection chambers by half.",
              "The accessible type changes only the bathroom partition, bed and door width — no "
              "structural change — so any unit can be converted later."):
        y = s.para(s.notes_x0, y, t, 1.65, s.notes_w) - 1.0
    s.save()


if __name__ == "__main__":
    d01("out/D-01_massing.pdf")
    d02("out/D-02_unit_typology.pdf")
