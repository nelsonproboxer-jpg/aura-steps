"""A-04  Typical studio unit - ground floor plan 1:50 (furnished)."""
from shapely.geometry import box
import model as M
import geom as G
from cad import (Sheet, View, scale_bar, view_title, notes_block, north_arrow,
                 INK, GREY, LGREY, PAVE, GRASS_D, WIND, white, rgb)

INFO = dict(number="A-04", title="TYPICAL STUDIO UNIT — FLOOR PLAN",
            subtitle="Furnished layout of Unit 3 (standard hand). Units 2, 4 and 6 are mirror images.",
            scale="1:50 (plan)  ·  1:150 (diagram)  ·  1:500 (key)")


def leaders(s, v, items, X, xr, size=1.75, width=44, min_gap=1.2):
    """items: (target_x, target_y, text).  Text stacked in a column at paper X,
    each note placed at its target height where possible; leader runs
    horizontally from the target to xr (model x at plan edge) then to text."""
    placed = []
    for (tx, ty, txt) in items:
        P = v.P(tx, ty)
        lines = s.wrap(txt, size, width)
        hgt = len(lines) * size * 1.22
        placed.append([P, lines, hgt, P[1] + 0.6])
    # resolve overlaps top -> bottom
    placed.sort(key=lambda p: -p[3])
    for k in range(1, len(placed)):
        prev = placed[k - 1]
        lim = prev[3] - prev[2] - min_gap
        if placed[k][3] > lim:
            placed[k][3] = lim
    Xe = v.P(xr, 0)[0]
    for P, lines, hgt, ytop in placed:
        yl = ytop - 0.6          # leader arrives at first-line mid-height
        s.c.setFillColor(INK)
        s.c.circle(P[0], P[1], 0.38, stroke=0, fill=1)
        pts = [(P[0], P[1]), (X - 2.5, yl), (X - 0.6, yl)]
        p = s.c.beginPath(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        s.pen("f"); s.c.drawPath(p, stroke=1, fill=0)
        y = ytop - size * 0.95
        for ln in lines:
            s.text(X, y, ln, size)
            y -= size * 1.22


def build(path):
    s = Sheet(path, INFO)
    s.frame()
    i = M.TYPICAL_UNIT
    gx0, gx1 = M.GRID_X[i - 1], M.GRID_X[i]
    A, B, C = M.GRID_Y["A"], M.GRID_Y["B"], M.GRID_Y["C"]
    h = M.T_EXT / 2
    W = {op.tag: op for op in M.UNIT_OPENINGS}
    F = {f[4]: f for f in M.UNIT_FURN}

    def U(u):
        return M.to_global(i, u, 0)[0]

    def Pg(u, vv):
        return M.to_global(i, u, vv)

    # ------------------------------------------------ plan window ----
    cx0, cx1 = gx0 - 0.80, gx1 + 0.80
    cy0, cy1 = M.PLINTH_Y0 - 0.45, M.BAR_Y1 + 0.75
    clip = box(cx0, cy0, cx1, cy1)
    v = View(s, 50, ox=54, oy=34, mx0=cx0, my0=cy0)

    court = box(cx0, cy0, cx1, M.PLINTH_Y0)
    rear = box(cx0, M.BAR_Y1 + 0.6, cx1, cy1)
    for g, sd in ((court, 5), (rear, 9)):
        v.shape(g, None, fill=rgb("#f3f5ef"))
        v.stipple(g, 0.35, 0.08, GRASS_D, seed=sd)
    apron = box(cx0, M.BAR_Y1, cx1, M.BAR_Y1 + 0.6)
    v.shape(apron, None, fill=PAVE)
    v.line(cx0, M.BAR_Y1 + 0.6, cx1, M.BAR_Y1 + 0.6, "f")
    v.text(gx0 + 0.15, M.BAR_Y1 + 0.22, "600 concrete apron + drain", 1.5, color=GREY)

    G.draw_bar_plan(v, 50, clip=clip, detail=True)
    v.line(cx0, M.PLINTH_Y0, cx1, M.PLINTH_Y0, "m")

    # break lines on the clip sides
    for x in (cx0, cx1):
        X = v.P(x, 0)[0]
        Y0, Y1 = v.P(0, cy0)[1], v.P(0, cy1)[1]
        zy = (v.P(0, M.BAR_Y0)[1] + v.P(0, M.BAR_Y1)[1]) / 2
        pts = [(X, Y0), (X, zy - 2.5), (X - 1.4, zy - 0.8), (X + 1.4, zy + 0.8), (X, zy + 2.5), (X, Y1)]
        p = s.c.beginPath(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        s.pen("t"); s.c.drawPath(p, stroke=1, fill=0)

    # ------------------------------------------------ grids ----
    top, bot, left = cy1 + 1.08, cy0 - 1.05, cx0 - 1.45
    for x, lab in ((gx0, str(i)), (gx1, str(i + 1))):
        v.grid_line(x, bot + 0.16, x, top - 0.16)
        v.grid_bubble(x, top, lab)
        v.grid_bubble(x, bot, lab)
    for y, lab in ((A, "A"), (B, "B"), (C, "C")):
        v.grid_line(left + 0.16, y, cx1 + 0.15, y)
        v.grid_bubble(left, y, lab)

    # ------------------------------------------------ dimensions ----
    o0, i0, i1, o1 = gx0 - h, gx0 + h, gx1 - h, gx1 + h
    v.dim_chain([o0, i0, U(W["W2"].u0), U(W["W2"].u1), U(W["W3"].u0), U(W["W3"].u1), i1, o1],
                cy1 + 0.28, "x", ext_from=M.BAR_Y1 + 0.62)
    v.dim_chain([gx0, gx1], cy1 + 0.58, "x")
    v.dim_chain([o0, i0, U(W["W1"].u0), U(W["W1"].u1), U(W["D1"].u0), U(W["D1"].u1), i1, o1],
                cy0 - 0.28, "x", ext_from=M.PLINTH_Y0 - 0.02, side=-1)
    v.dim_chain([gx0, gx1], cy0 - 0.58, "x", side=-1)
    v.dim_chain([M.PLINTH_Y0, M.BAR_Y0, B + h, C - h, M.BAR_Y1], cx0 - 0.40, "y")
    v.dim_chain([A, B, C], cx0 - 0.80, "y")
    # internal chains
    v.dim_chain([i0, U(M.PART_U[0]), U(M.PART_U[1]), i1], B + 4.80, "x", ext_from=B + M.PART_V[0])
    kit = F["kitchen"]
    v.dim_chain([B + h, B + kit[1], B + kit[3], B + M.PART_V[0], B + M.PART_V[1], C - h],
                U(3.32), "y", side=1)
    v.dim_chain([B + h, B + F["shelf"][1], B + F["wardrobe"][1], B + F["wardrobe"][3], C - h],
                U(1.62), "y", side=1)

    # ------------------------------------------------ labels ----
    def room(u, vv, name, sub=None, size=2.3):
        x, y = Pg(u, vv)
        v.text(x, y, name, size, "Sans-B", anchor="c")
        if sub:
            v.text(x, y - 0.21, sub, 1.7, anchor="c", color=GREY)

    a = M.areas()
    room_area = a["unit_net"] - M.BATH_W * M.BATH_D - M.T_INT * (M.BATH_D + (M.IR - M.PART_U[0]))
    room(1.95, 3.33, "LIVING / STUDY")
    room(0.80, 5.02, "SLEEPING", None, 2.1)
    room(3.29, 5.55, "BATH", f"{M.BATH_W * M.BATH_D:.1f} m²", 1.9)
    v.text(*Pg(2.86, 1.18), "KITCHENETTE", 1.55, "Sans-B", anchor="c")
    v.text(*Pg(1.95, 3.10), f"studio room {room_area:.1f} m²", 1.7, anchor="c", color=GREY)
    room(2.05, -1.62, "VERANDA — SHADED THRESHOLD", None, 2.0)
    v.text(*Pg(2.05, -1.86), "900 private zone + 1275 clear shared walkway", 1.6, anchor="c", color=GREY)

    v.level(*Pg(2.05, 0.95), "FFL +0.450")
    v.level(*Pg(2.62, 5.95), "+0.430", note="wet room")
    v.level(*Pg(0.45, -0.75), "+0.450", note="veranda, falls 1:80")
    v.level(gx0 - 0.55, M.PLINTH_Y0 - 0.25, "±0.000", note="courtyard")

    for op in M.UNIT_OPENINGS:
        um = (op.u0 + op.u1) / 2
        if op.wall == "front":
            um, vv = (um, -0.42) if op.tag == "W1" else (op.u0 + 0.25, -0.42)
        elif op.wall == "rear":
            vv = M.UNIT_D + 0.38
        else:
            um, vv = op.u0 + 0.22, M.PART_V[0] - 0.40
        v.tag(*Pg(um, vv), op.tag)

    # section marks (lines shared with sheet A-07)
    v.section_mark(M.SEC_A_X, top - 0.12, M.SEC_A_X, bot + 0.12, "A", "A-07", look=-1)
    v.section_mark(cx1 + 0.42, M.SEC_B_Y, cx0 - 0.10, M.SEC_B_Y, "B", "A-07", look=-1)

    # ------------------------------------------------ leaders ----
    LX = v.P(cx1, 0)[0] + 10.5
    leaders(s, v, [
        (gx1 + 0.06, C - 0.05, "RC column 225x225 at every grid intersection; ring beam at +3.600"),
        (*Pg(3.55, 6.95), "Wet room: level-access shower, linear drain, glass screen; 300x300 non-slip tiles"),
        (*Pg(2.62, 5.25), "Storage deck over bathroom (dashed): bath ceiling at 2.40 m; deck reached from sleeping zone"),
        (*Pg(3.65, 4.92), "D2 800 sliding door — no door swing in the bathroom"),
        (gx1 + 0.02, B + 4.2, "225 sandcrete party wall up to the roof (fire + sound separation); "
                              "plumbing shared with the mirrored neighbour"),
        (*Pg(3.80, 2.9), "Kitchenette 2400: under-counter fridge, sink, 2-burner hob; wall cabinets over "
                         "(dashed); extractor hood ducted out"),
        (*Pg(0.55, 3.87), "Storage divider: open shelves (living side) + 1300 wardrobe with sliding doors (sleeping side)"),
        (*Pg(4.2, -0.45), "Perforated (honeycomb) block privacy screen, 900 long, between thresholds: filters dust, lets air through"),
        (*Pg(4.12, -2.42), "Veranda column 225x225; eaves 600 beyond shade W1 and D1 from high sun"),
    ], LX, cx1, width=46)

    # ------------------------------------------------ right column ----
    RX = 233
    view_title(s, RX, 274, "TYPICAL UNIT — GROUND FLOOR PLAN", 50, num=1, size=3.2)
    scale_bar(s, RX + 9.5, 258.5, 50, 3, 0.5, label=False)

    # key plan
    s.text(RX, 244, "KEY PLAN", 2.5, "Sans-B")
    s.line(RX, 242.8, RX + s.tw("KEY PLAN", 2.5, "Sans-B"), 242.8, "m")
    s.text(RX, 239.6, "1:500  ·  wet cores paired across grids 2, 4, 6", 1.75, color=GREY)
    kv = View(s, 500, ox=RX + 2, oy=218, mx0=M.BAR_X0, my0=M.PLINTH_Y0)
    kv.rect(M.BAR_X0, M.PLINTH_Y0, M.BAR_X1, M.BAR_Y0, "xf", fill=PAVE)
    for u in range(1, M.N_UNITS + 1):
        x0, x1 = M.GRID_X[u - 1], M.GRID_X[u]
        on = (u == i)
        kv.rect(x0, B, x1, C, "f", fill=rgb("#444444") if on else white)
        kv.text((x0 + x1) / 2, B + 4.0, str(u), 2.2, "Sans-B", anchor="c", color=white if on else INK)
        kv.text((x0 + x1) / 2, B + 2.2, "mirr." if u % 2 == 0 else "std", 1.4, anchor="c",
                color=white if on else GREY)
        wc = x1 - 0.9 if u % 2 else x0 + 0.9          # wet core marker
        kv.circle(wc, C - 1.2, 0.45, "hair", fill=rgb("#9cc3cf"))
    kv.text(M.BAR_X0, M.PLINTH_Y0 - 1.6, "veranda (south, courtyard side)", 1.45, color=GREY)
    north_arrow(s, RX + 94, 228, 3.6)

    # unit logic diagram
    ty = 202
    s.text(RX, ty, "UNIT LOGIC", 2.5, "Sans-B")
    s.line(RX, ty - 1.2, RX + s.tw("UNIT LOGIC", 2.5, "Sans-B"), ty - 1.2, "m")
    s.text(RX, ty - 4.4, "1:150  ·  privacy gradient and cross-ventilation", 1.75, color=GREY)
    dv = View(s, 150, ox=RX + 4, oy=ty - 76, mx0=0, my0=-2.4)
    Z = [((0, -2.4, 4.2, 0), PAVE, "THRESHOLD", "semi-private"),
         ((0, 0, 4.2, 3.7), rgb("#f3e2c0"), "DAY", "live · study · cook"),
         ((0, 3.7, 2.3, 7.5), rgb("#d8e3ef"), "NIGHT", "sleep · store"),
         ((2.3, 4.95, 4.2, 7.5), rgb("#bfdbe2"), "WET", "bath"),
         ((3.45, 1.4, 4.2, 3.8), rgb("#bfdbe2"), "", "")]
    for (a0, b0, a1, b1), col, n1, n2 in Z:
        dv.rect(a0, b0, a1, b1, "f", fill=col)
        if n1:
            xm = (a0 + a1) / 2 - (0.35 if n1 == "DAY" else 0)
            dv.text(xm, (b0 + b1) / 2 + 0.05, n1, 1.7, "Sans-B", anchor="c")
            dv.text(xm, (b0 + b1) / 2 - 0.45, n2, 1.35, anchor="c", color=GREY)
    dv.rect(0, 0, 4.2, 7.5, "m")
    dv.line(1.2, -3.1, 1.2, 8.0, "t", WIND)
    X, Y = dv.P(1.2, 8.0)
    p = s.c.beginPath(); p.moveTo(X, Y + 1.8); p.lineTo(X - 1.0, Y); p.lineTo(X + 1.0, Y); p.close()
    s.c.setFillColor(WIND); s.c.drawPath(p, stroke=0, fill=1)
    X, Y = dv.P(1.55, 8.1)
    s.text(X, Y, "S → N cross-ventilation through W1 → W2", 1.5, color=WIND)
    for (yy, t) in ((6.6, "Quiet north garden strip; cool, glare-free light"),
                    (4.8, "Wet core on the party wall, shared with the mirrored neighbour"),
                    (1.9, "Day zone opens to the shaded veranda and courtyard"),
                    (-1.0, "Threshold: door mat, bench, screen; controls dust at the entry")):
        X, Y = dv.P(4.55, yy)
        s.para(X, Y, t, 1.5, 34, color=GREY)
    X, Y = dv.P(0, -3.2)
    s.text(X, Y - 1.0, "COURTYARD  (public → private)", 1.5, "Sans-B", color=GREY)

    # area schedule
    ty = 112
    s.text(RX, ty, "AREA SCHEDULE — ONE UNIT", 2.4, "Sans-B")
    s.line(RX, ty - 1.2, RX + 98, ty - 1.2, "m")
    rows = [("Studio room (living + sleeping + kitchenette)", room_area, False),
            ("Bathroom (wet room)", M.BATH_W * M.BATH_D, False),
            ("Partitions", a["unit_net"] - room_area - M.BATH_W * M.BATH_D, False),
            ("Net internal area", a["unit_net"], True),
            ("Gross area (party-wall centres, outer faces)", a["unit_gross"], False),
            ("Veranda threshold + walkway", a["veranda"], False)]
    yy = ty - 4.6
    for n, val, bold in rows:
        f = "Sans-B" if bold else "Sans"
        s.text(RX, yy, n, 1.9, f)
        s.text(RX + 98, yy, f"{val:.2f} m²", 1.9, f, anchor="r")
        s.line(RX, yy - 1.0, RX + 98, yy - 1.0, "hair", LGREY)
        yy -= 3.3

    # door & window schedule
    ty = yy - 4.0
    s.text(RX, ty, "DOOR & WINDOW SCHEDULE", 2.4, "Sans-B")
    s.line(RX, ty - 1.2, RX + 98, ty - 1.2, "m")
    cols = [0, 7, 24, 40]
    yy = ty - 4.4
    for cx, t in zip(cols, ["TAG", "W x H", "SILL / HEAD", "DESCRIPTION"]):
        s.text(RX + cx, yy, t, 1.5, "Sans-B", color=GREY)
    yy -= 3.2
    desc = {"D1": "Hardwood flush door, steel frame; louvred fanlight 900x300 over for secure night ventilation",
            "D2": "Sliding door, moisture-resistant board, surface track",
            "W1": "Aluminium casement + insect/dust screen; shaded by veranda",
            "W2": f"Aluminium casement + insect/dust screen; {M.HOOD*1000:.0f} concrete hood",
            "W3": "High-level aluminium louvre, obscure glass"}
    for op in M.UNIT_OPENINGS:
        s.text(RX + cols[0], yy, op.tag, 1.8, "Sans-B")
        s.text(RX + cols[1], yy, f"{round((op.u1 - op.u0) * 1000)} x {round((op.head - op.sill) * 1000)}", 1.8)
        s.text(RX + cols[2], yy, f"{op.sill:.3f} / {op.head:.3f}", 1.8)
        y2 = s.para(RX + cols[3], yy, desc[op.tag], 1.6, 58)
        yy = min(yy - 3.0, y2 - 0.9)
        s.line(RX, yy + 1.9, RX + 98, yy + 1.9, "hair", LGREY)
    s.text(RX, yy - 2.0, "Section lines A–A and B–B are drawn on sheet A-07.", 1.7, "Sans-I", color=GREY)

    notes_block(s, [
        "Single-loaded block: every unit has two outside walls (south and north), so air moves "
        "straight through the plan. W1 and W2 sit on one axis for cross-ventilation.",
        "Privacy gradient: courtyard → veranda threshold → day zone → night zone. The bedroom "
        "faces the quiet north garden strip.",
        "Kitchen and bathroom share one party wall and mirror the next unit, so one plumbing "
        "stack serves two units.",
        "Finishes: 300x300 porcelain floor tiles; ceramic splashback to kitchen and full-height "
        "tiling in the shower; PVC ceiling at 3.0 m (2.4 m over the bathroom).",
        "Step-free from the ramp: 15 mm max. threshold at D1; 850 clear opening. Unit 6 is the "
        "accessible variant (enlarged bathroom, 1500 turning circle), shown on A-05.",
        "Harmattan: door-mat well in the threshold, fly/dust screens to all openings, "
        "perforated block screens between thresholds.",
    ], title="DESIGN NOTES")
    s.save()


if __name__ == "__main__":
    build("out/A-04_typical_unit.pdf")
