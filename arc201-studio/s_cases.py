"""C-01 / C-02  Case studies (local: Ngarannam, Nigeria; foreign: Kampung Admiralty, Singapore).

Photographs and published drawings are the architects'/photographers' work,
reproduced for coursework with credits.  They are NOT committed to the
(public) repository - see .gitignore.
"""
import os
from PIL import Image
import model as M
from cad import (Sheet, INK, GREY, LGREY, PAVE, WIND, ACCENT, SUN, TREE, TREE_D, white, rgb,
                 paper_arrow, view_title)

A = os.path.join(os.path.dirname(__file__), "assets")
PROC = os.path.join(A, "_proc")
os.makedirs(PROC, exist_ok=True)
GOOD = rgb("#3c7d4f")
BAD = rgb("#b5452b")


def photo(s, path, x, y, w, h, focus=(0.5, 0.5), box=None, mode="cover", caption=None,
          border=True):
    """Place an image in a w x h mm frame.  box = crop fractions (l, t, r, b)."""
    im = Image.open(path).convert("RGB")
    if box:
        W, H = im.size
        im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    W, H = im.size
    tr = w / h
    if mode == "cover":
        if W / H > tr:
            nw = int(H * tr)
            x0 = int((W - nw) * focus[0])
            im = im.crop((x0, 0, x0 + nw, H))
        else:
            nh = int(W / tr)
            y0 = int((H - nh) * focus[1])
            im = im.crop((0, y0, W, y0 + nh))
        dx, dy, dw, dh = x, y, w, h
    else:  # contain on white
        if W / H > tr:
            dw, dh = w, w * H / W
        else:
            dw, dh = h * W / H, h
        dx, dy = x + (w - dw) / 2, y + (h - dh) / 2
    px = 12  # px per mm (~300 dpi)
    im.thumbnail((int(dw * px), int(dh * px)))
    out = os.path.join(PROC, f"{abs(hash((path, x, y, w, h, box, mode)))}.jpg")
    im.save(out, quality=86)
    s.c.drawImage(out, dx, dy, dw, dh)
    if border:
        s.rect(x, y, w, h, pen="hair", color=LGREY)
    if caption:
        s.para(x, y - 2.3, caption, 1.45, w, color=GREY)
    return dx, dy, dw, dh


def head(s, x, y, num, title, w=None):
    c = s.c
    c.setFillColor(INK)
    c.circle(x + 2.2, y + 0.8, 2.2, stroke=0, fill=1)
    s.text(x + 2.2, y + 0.05, str(num), 2.1, "Sans-B", anchor="c", color=white)
    s.text(x + 6.0, y, title, 2.5, "Sans-B")
    if w:
        s.line(x, y - 1.4, x + w, y - 1.4, "hair", LGREY)


def data_table(s, x, y, rows, w, size=1.8):
    for k, v in rows:
        s.text(x, y, k, size - 0.15, "Sans-B", color=GREY)
        y2 = s.para(x + 22, y, v, size, w - 22)      # y2 = next baseline below the text
        sep = y2 + size * 1.25 - size * 0.55 - 0.6
        s.line(x, sep, x + w, sep, "hair", LGREY)
        y = sep - size - 0.9
    return y


def lessons(s, x, y, w, title, items, good=True):
    col = GOOD if good else BAD
    s.c.setFillColor(col)
    s.rect(x, y - 0.9, w, 4.4, pen=None, fill=col)
    s.text(x + 1.5, y + 0.35, title, 2.2, "Sans-B", color=white)
    y -= 5.0
    for k, (t, ap) in enumerate(items, 1):
        s.text(x, y, f"{k}", 2.0, "Sans-B", color=col)
        y = s.para(x + 4, y, t, 2.0, w - 4)
        y = s.para(x + 4, y + 0.1, ("→ applied: " if good else "✕ avoided by: ") + ap, 1.8, w - 4,
                   font="Sans-I", color=GREY) - 2.2
    return y


# ===================================================== C-02 KAMPUNG ADMIRALTY ==
def sheet_c02(path):
    ka = lambda f: os.path.join(A, "ka", f)
    s = Sheet(path, dict(number="C-02", title="CASE STUDY 2 — KAMPUNG ADMIRALTY, SINGAPORE",
                         subtitle="Foreign precedent (1.4° N, inside the 15° N–15° S band): studio "
                                  "apartments with shared community facilities, WOHA 2017.",
                         scale="NTS"))
    s.frame()
    # -------- row 1
    head(s, 19, 280.5, 1, "THE PROJECT")
    photo(s, ka("KA_06.jpg"), 19, 196, 117, 80, focus=(0.5, 0.5),
          caption="Two studio blocks above the green podium; public floors below.  Photo © K. Kopter")
    photo(s, ka("1st_storey_plan-001.jpg"), 140, 196, 57, 80, mode="contain",
          box=(0.0, 0.0, 1.0, 0.86),
          caption="Site layout: 1st-storey plan, community plaza under the podium (WOHA)")
    X = 203
    s.text(X, 279.5, "PROJECT DATA", 1.8, "Sans-B", color=GREY)
    y = data_table(s, X, 275.0, [
        ("Architect", "WOHA, Singapore"),
        ("Client", "Housing & Development Board (HDB)"),
        ("Location", "Admiralty, Singapore — about 1.4° N, hot-humid tropics"),
        ("Completed", "2017; officially opened 12 May 2018"),
        ("Site / GFA", "8,981 m² site;  32,331.6 m² gross floor area"),
        ("Housing", "Two residential blocks, about 100 studio apartments (36 m² and 45 m²), "
                    "11 storeys overall"),
        ("Shared", "Community plaza (L1), 900-seat hawker centre (L2), medical centre (L3–4), "
                   "community park and gardens on the podium roof"),
        ("Award", "World Building of the Year, World Architecture Festival 2018"),
    ], 131)
    y -= 1.5
    s.text(X, y, "WHY THIS PRECEDENT", 1.8, "Sans-B", color=GREY)
    s.para(X, y - 3.2, "Same building type as ours — compact studio apartments for one user "
           "group, in a hot tropical climate — with the shared facilities planned into the "
           "scheme instead of added later. Studied for space-saving planning, shared-amenity "
           "integration, shading and circulation clarity (brief, section 4B).", 1.75, 131)

    # -------- row 2: unit logic, interior, circulation
    head(s, 19, 186.5, 2, "TYPICAL UNIT LOGIC")
    dx, dy, dw, dh = photo(s, ka("SA_plan-001.jpg"), 19, 104, 92, 78, mode="contain",
                           box=(0.2, 0.30, 0.8, 0.69), border=False)
    s.rect(19, 104, 92, 78, pen="hair", color=LGREY)
    # overlay: mirrored wet-core pairs + buddy benches (positions as fractions of the crop)
    def F(fx, fy):
        return dx + fx * dw, dy + (1 - fy) * dh
    c = s.c
    for fx, fy in ((0.255, 0.53), (0.745, 0.53), (0.5, 0.15), (0.5, 0.89)):
        X0, Y0 = F(fx, fy)
        c.setFillColor(rgb("#3a8fb7")); c.setStrokeColor(rgb("#3a8fb7"))
        s.pen(0.5, rgb("#3a8fb7"))
        c.circle(X0, Y0, 3.0, stroke=1, fill=0)
    s.text(dx + 1, dy + 2.0, "○ mirrored kitchen/bath pairs on shared shafts", 1.45, "Sans-B",
           color=rgb("#3a8fb7"))
    s.text(dx + 1, dy - 2.3, "WOHA typical cluster: 8 studios per lift lobby (legend: 36 m² + 45 m² "
           "units, buddy benches)", 1.45, color=GREY)
    photo(s, ka("KAMPUNG_ADMIRALTY_PBH_005.jpg"), 115, 140, 84, 42,
          caption="Studio interior: living at the door, bedroom beyond.  Photo © Patrick Bingham-Hall")
    s.para(115, 132.5, "Eight studios share each lift lobby: four of 36 m² and four of 45 m². "
           "Units are mirrored in pairs, so kitchens and bathrooms meet back-to-back on shared "
           "service shafts. Living room at the entrance, bedroom at the outer end: the most "
           "private room is furthest from the lobby. A 'buddy bench' sits outside the front "
           "doors so neighbours can sit and talk.", 1.7, 84)

    # circulation / stacking diagram (vector)
    X0, Y0 = 206, 106
    head(s, 203, 186.5, 3, "CIRCULATION + STACKING (diagram)")
    levels = [("L1  COMMUNITY PLAZA (public)", rgb("#f4d9a8"), 9),
              ("L2  HAWKER CENTRE", rgb("#f4d9a8"), 9),
              ("L3–4  MEDICAL CENTRE", rgb("#f4d9a8"), 13),
              ("ROOF: COMMUNITY PARK", rgb("#cfe3c0"), 7)]
    y = Y0 + 4
    for lab, col, hh in levels:
        s.rect(X0, y, 80, hh, pen="f", fill=col)
        s.text(X0 + 38, y + hh / 2 - 0.7, lab, 1.6, "Sans-B", anchor="c")
        y += hh
    for bx in (X0 + 4, X0 + 54):
        s.rect(bx, y, 22, 26, pen="f", fill=rgb("#a9c7de"))
        for k in range(1, 5):
            s.line(bx, y + k * 5.2, bx + 22, y + k * 5.2, "hair", white)
        s.text(bx + 13, y + 12, "STUDIOS", 1.5, "Sans-B", anchor="c")
    s.text(X0 + 40, y + 28.2, "two residential blocks, ~100 studios", 1.5, anchor="c", color=GREY)
    for cx in (X0 + 7.5, X0 + 72.5):
        paper_arrow(s, [(cx, Y0 + 2), (cx, y + 23)], 0.5, INK, 1.6, both=True)
    s.text(X0 + 7.5, Y0 - 1.2, "lift cores", 1.4, anchor="c", color=GREY)
    paper_arrow(s, [(X0 - 7, Y0 + 8.5), (X0 + 2, Y0 + 8.5)], 0.6, ACCENT, 1.7)
    s.line(X0 - 2, Y0 + 4, X0 + 84, Y0 + 4, "m")
    tx = X0 + 86
    s.para(tx, Y0 + 60, "Public at the bottom, homes at the top: a vertical privacy gradient.",
           1.6, 42, font="Sans-B")
    s.para(tx, Y0 + 47, "Residents go from the shaded plaza to the lift cores and up past "
           "every shared facility to their cluster — daily routes cross the community "
           "spaces.", 1.6, 42)
    s.para(tx, Y0 + 26, "Each cluster: lift core → naturally lit lobby → side galleries → "
           "8 front doors. Short, legible routes.", 1.6, 42)
    s.para(tx, Y0 + 10, "Our version is horizontal: road → gate → courtyard → veranda → unit.",
           1.6, 42, font="Sans-I", color=GREY)

    # -------- row 3: lessons + photos
    lessons(s, 19, 96, 116, "5 MERITS — TRANSFERABLE", [
        ("Studios mirrored in pairs on shared wet cores: fewer service shafts, simpler building.",
         "our units mirror across grids 2, 4, 6 (A-05)"),
        ("A bench at the front door turns the threshold into a place to meet neighbours.",
         "bench + 900 private zone at every veranda threshold (A-04)"),
        ("Shared facilities sit on residents' daily route, so they get used.",
         "common room and laundry on the gate-to-courtyard route (A-03)"),
        ("Homes designed for natural cross-ventilation and good daylight (architects' stated aim).",
         "single-loaded block, windows on both long walls (A-01)"),
        ("Universal design for its elderly users: step-free routes and accessible homes.",
         "1:12 ramp, accessible Unit 6, accessible WC (A-05)"),
    ])
    lessons(s, 140, 96, 116, "5 DEMERITS — AVOIDABLE", [
        ("High-rise: every resident depends on lifts and power — fragile where grid power is "
         "unreliable.", "single-storey walk-up, no lifts"),
        ("Roof gardens need waterproofing, irrigation and constant upkeep — too costly for a "
         "small NYSC lodge.", "ground-level lawn and trees, rainwater tank for irrigation"),
        ("Front doors open off a shared internal lobby, with less daylight and air than an "
         "open veranda.", "single-loaded open veranda for every unit"),
        ("A mixed-use podium needs several agencies and a large budget — hard to copy as a "
         "quick, cheap prototype.", "one repeatable RC-frame bay"),
        ("Homes sit high above the ground, with little direct link to outdoor space.",
         "every studio opens straight onto the courtyard"),
    ], good=False)
    for k, (f, cap) in enumerate((
            ("KAMPUNG_ADMIRALTY_PBH_072_v2.jpg", "Façade: each window sits in a deep projecting frame that shades the glass.  © P. Bingham-Hall"),
            ("_DS30183.jpg", "Block entrance and façade detail.  © Darren Soh"),
            ("KA_70.jpg", "Studio blocks above the public podium.  © K. Kopter"))):
        photo(s, ka(f), 19 + k * 80, 17, 76, 30, focus=(0.5, 0.35), caption=cap)
    photo(s, ka("KAMPUNG_ADMIRALTY_PBH_077.jpg"), 261, 56, 73, 40, focus=(0.5, 0.45),
          caption="Community park on the podium.  © Patrick Bingham-Hall")
    photo(s, ka("KAMPUNG_ADMIRALTY_PBH_079.jpg"), 261, 14.5, 73, 34,
          caption="Shaded, naturally ventilated community plaza (L1).  © Patrick Bingham-Hall")
    y = s.notes_top - 4.2
    s.text(s.notes_x0, y, "SOURCES", 1.7, "Sans-B", color=GREY)
    y -= 3.4
    for t in ("ArchDaily, 'Kampung Admiralty / WOHA', archdaily.com/904646 — drawings by WOHA; "
              "photographs by Patrick Bingham-Hall, Darren Soh, K. Kopter.",
              "Wikipedia, 'Kampung Admiralty' (facilities by level, opening date, unit count).",
              "World Architecture Festival 2018 (Building of the Year).",
              "Images reproduced for academic study only; all rights remain with their owners."):
        y = s.para(s.notes_x0, y, t, 1.6, s.notes_w) - 1.0
    s.save()


# ===================================================== C-01 NGARANNAM ==========
def sheet_c01(path):
    ng = lambda n: os.path.join(A, "ng", f"ngarannam-resettlement-town-oshinowo-studio_{n}.jpg")
    s = Sheet(path, dict(number="C-01", title="CASE STUDY 1 — NGARANNAM RESETTLEMENT TOWN, BORNO",
                         subtitle="Local precedent: a repeatable, climate-responsive housing estate "
                                  "in north-east Nigeria, Oshinowo Studio 2022.",
                         scale="NTS"))
    s.frame()
    head(s, 19, 280.5, 1, "THE PROJECT")
    photo(s, ng(16), 19, 196, 117, 80,
          caption="Aerial: grid of walled house compounds; market with pergola stalls along the "
                  "main road.  Photo © Tolu Sanusi")
    photo(s, ng(3), 140, 238, 57, 38, caption="Repeated house type.  © Tolu Sanusi")
    photo(s, ng(1), 140, 196, 57, 36, caption="Market: shaded steel pergolas.  © Tolu Sanusi")
    X = 203
    s.text(X, 279.5, "PROJECT DATA", 1.8, "Sans-B", color=GREY)
    y = data_table(s, X, 275.0, [
        ("Architect", "Oshinowo Studio, Lagos (lead architect Tosin Oshinowo)"),
        ("Client", "UNDP with the Government of Nigeria and Borno State (Lake Chad Basin "
                   "Regional Stabilization Facility)"),
        ("Location", "Ngarannam, Borno State — Sahel savanna: very hot, dry, Harmattan dust"),
        ("Completed", "2022; handed over 22 October 2022"),
        ("Scale", "35,264 m² project area; 500 UNDP houses + 304 by Borno State (804 in all); "
                  "first 360 were two-bedroom houses, each with its own bathroom and toilet"),
        ("Shared", "Market, school, health centre, police post, solar street lights"),
        ("Context", "Rebuilds a community destroyed in 2015, when more than 3,000 people "
                    "were displaced; designed with the community around Kanuri culture"),
    ], 131)
    y -= 1.5
    s.text(X, y, "WHY THIS PRECEDENT", 1.8, "Sans-B", color=GREY)
    s.para(X, y - 3.2, "A Nigerian mass-housing estate: one house type repeated hundreds of "
           "times, built quickly and cheaply, for a harsh savanna climate with Harmattan "
           "dust — the same questions our prototype asks in Abuja.", 1.75, 131)

    # ---- row 2: interpretive diagrams (no plans were published)
    head(s, 19, 186.5, 2, "TYPICAL UNIT LOGIC (interpretive diagram)")
    c = s.c
    ox, oy = 21, 114
    # compound wall + yard + house + veranda (NTS)
    s.rect(ox, oy, 56, 60, pen="m", fill=rgb("#f3eadb"))
    s.rect(ox + 4, oy + 34, 48, 22, pen="m", fill=rgb("#e2cfae"))
    s.rect(ox + 4, oy + 26, 48, 8, pen="t", fill=PAVE)
    for k in range(5):
        s.rect(ox + 5 + k * 11.2, oy + 26, 1.2, 1.2, pen=None, fill=INK)
    s.text(ox + 28, oy + 46, "ROOMS", 2.0, "Sans-B", anchor="c")
    s.text(ox + 28, oy + 43, "2 bedrooms + bath/WC", 1.5, anchor="c", color=GREY)
    s.text(ox + 28, oy + 29.2, "VERANDA (shade)", 1.6, "Sans-B", anchor="c")
    s.text(ox + 28, oy + 15, "PRIVATE YARD", 1.9, "Sans-B", anchor="c")
    s.text(ox + 28, oy + 12, "cooking, washing, family life", 1.5, anchor="c", color=GREY)
    s.rect(ox + 24, oy - 0.8, 8, 1.6, pen="t", fill=rgb("#2f5fa8"))
    s.text(ox + 28, oy - 3.4, "gate in compound wall", 1.45, anchor="c", color=GREY)
    paper_arrow(s, [(ox + 28, oy - 6.0), (ox + 28, oy + 6)], 0.6, ACCENT, 1.6)
    paper_arrow(s, [(ox + 28, oy + 19), (ox + 28, oy + 25.5)], 0.6, ACCENT, 1.6)
    s.text(ox + 59, oy + 56, "public street", 1.6, "Sans-B")
    s.para(ox + 59, oy + 52, "→ gate → private yard → shaded veranda → rooms", 1.6, 32)
    s.text(ox + 59, oy + 38, "roof", 1.6, "Sans-B")
    s.para(ox + 59, oy + 34.5, "pitched metal roof, deep eaves; small vents high in the gable "
           "let hot air out", 1.55, 32)
    s.text(ox + 59, oy + 18, "walls", 1.6, "Sans-B")
    s.para(ox + 59, oy + 14.5, "textured earth-tone render with relief patterns; coloured "
           "steel doors and shutters", 1.55, 32)
    s.para(19, 103.5, "Drawn from the architects' description and published photographs; "
           "no plans were published, so this diagram is not to scale.", 1.45, 90,
           font="Sans-I", color=GREY)

    head(s, 115, 186.5, 3, "CLIMATE + IDENTITY (photographs)")
    photo(s, ng(13), 115, 146, 42, 36, focus=(0.5, 0.3),
          caption="Gable vents + relief pattern")
    photo(s, ng(12), 160, 146, 39, 36, caption="Front porch on columns")
    photo(s, ng(7), 115, 107, 42, 32, caption="Shaded school veranda, shutters")
    photo(s, ng(11), 160, 107, 39, 32, caption="Compound wall + gate")
    s.text(115, 102.4, "All photographs © Tolu Sanusi", 1.4, color=GREY)

    head(s, 203, 186.5, 4, "SITE LAYOUT + CIRCULATION (interpretive)")
    gx, gy = 208, 108
    s.rect(gx, gy, 122, 70, pen="t", fill=rgb("#f6efe2"))
    # main road + market strip
    s.rect(gx + 98, gy, 10, 70, pen=None, fill=rgb("#dedad3"))
    for k in range(9):
        s.rect(gx + 109, gy + 3 + k * 7.4, 9, 5.6, pen="hair", fill=rgb("#9fc7a6"))
    s.text(gx + 103, gy + 35, "MAIN ROAD", 1.5, "Sans-B", anchor="c", rot=90)
    s.text(gx + 120.5, gy + 35, "MARKET", 1.5, "Sans-B", anchor="c", rot=90)
    # compounds grid
    for i in range(6):
        for j in range(5):
            x = gx + 4 + i * 15.5
            y_ = gy + 4 + j * 13
            s.rect(x, y_, 12, 10, pen="hair", fill=rgb("#efe2cc"))
            s.rect(x + 1.2, y_ + 5.2, 9.6, 3.8, pen=None, fill=rgb("#c8644c"))
    for i in range(1, 6):
        s.rect(gx + 4 + i * 15.5 - 3.5, gy, 3.5, 70, pen=None, fill=rgb("#faf6ee"))
    paper_arrow(s, [(gx + 103, gy + 2), (gx + 103, gy + 22)], 0.6, INK, 1.6)
    paper_arrow(s, [(gx + 98, gy + 30), (gx + 76, gy + 30)], 0.5, ACCENT, 1.5)
    paper_arrow(s, [(gx + 72, gy + 30), (gx + 72, gy + 20.5)], 0.4, ACCENT, 1.3)
    s.text(gx, gy - 4.2, "road + market (public)  →  residential streets  →  compound gates  →  "
           "yards (private)", 1.55, "Sans-B")
    s.text(gx, gy - 7.0, "Based on the published aerial photograph; schematic, not to scale. "
           "School, health centre and police post sit with the market.", 1.4, color=GREY)

    lessons(s, 19, 89, 155, "5 MERITS — TRANSFERABLE", [
        ("One house type repeated hundreds of times: fast, economical, easy to supervise on site.",
         "one 4.2 m bay repeated six times on one RC grid (A-05)"),
        ("A deep shaded porch between yard and rooms is the family's living space for most of "
         "the day.", "2.4 m veranda as every unit's shaded threshold (A-04)"),
        ("High gable vents and deep eaves let hot roof air out and shade the walls.",
         "eaves on all sides + continuous ridge vent (A-06, A-07)"),
        ("Colour, relief patterns and familiar forms, chosen with the community, make it feel "
         "like home.", "warm colours and patterned block screens on the veranda (A-08)"),
        ("Shared facilities (market, school, health centre) grouped on the main road, with "
         "solar street lights.", "pavilion, laundry and security grouped on the entry route (A-03)"),
    ])
    for k, (n, cap) in enumerate(((5, "School: shaded veranda along the classrooms"),
                                  (4, "Market stall: shade and trade"),
                                  (15, "Street: open, unplanted ground between houses"),
                                  (8, "Solar street lights along the roads"))):
        photo(s, ng(n), 19 + k * 79, 17, 75, 30, caption=cap + ".  © Tolu Sanusi")
    lessons(s, 180, 89, 154, "5 DEMERITS — AVOIDABLE", [
        ("Bare sandy ground between houses: it heats up, and Harmattan wind lifts the dust.",
         "shade trees, lawn, hedges and paved walks (A-03)"),
        ("High compound walls line the streets: long blank frontages, few eyes on the street.",
         "low front wall with railing; units overlook the courtyard"),
        ("Single-family compounds use a lot of land per household — too low-density for a "
         "750 m² urban plot.", "six studios on one compact block, 47.9% coverage"),
        ("Wide unpaved streets mean mud in the rains and dust in the dry season.",
         "paved walks, perimeter drains, permeable parking"),
        ("Raised porches and plinths are reached by steps; no ramps are evident in the "
         "published photographs.", "1:12 ramp and accessible Unit 6"),
    ], good=False)
    y = s.notes_top - 4.2
    s.text(s.notes_x0, y, "SOURCES", 1.7, "Sans-B", color=GREY)
    y -= 3.4
    for t in ("ArchDaily, 'Ngarannam Resettlement Town / Oshinowo Studio', archdaily.com/1034977 "
              "(project data, architects' text; photographs by Tolu Sanusi).",
              "Al Jazeera (18 Nov 2022), Guardian Nigeria and Leadership (Oct 2022): house numbers, "
              "handover, facilities.",
              "Dezeen (14 Jul 2022), designboom (Jul 2022): design intent and community consultation.",
              "Diagrams on this sheet are interpretive (no plans published). Images reproduced for "
              "academic study only; all rights remain with their owners."):
        y = s.para(s.notes_x0, y, t, 1.6, s.notes_w) - 1.0
    s.save()


if __name__ == "__main__":
    sheet_c01("out/C-01_case_study_local.pdf")
    sheet_c02("out/C-02_case_study_foreign.pdf")
