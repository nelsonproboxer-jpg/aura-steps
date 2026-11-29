"""P-01 Cover + drawing register;  P-02 Brief, programme + compliance check."""
import os
import model as M
import geom_site as GS
from s_cases import photo
from cad import Sheet, INK, GREY, LGREY, ACCENT, white, rgb

R = os.path.join(os.path.dirname(__file__), "out", "renders")
GOOD = rgb("#3c7d4f")

REGISTER = [
    ("P-01", "Cover + drawing register", "—"),
    ("P-02", "Brief, programme + compliance check", "—"),
    ("C-01", "Case study 1 — Ngarannam Resettlement Town (local)", "NTS"),
    ("C-02", "Case study 2 — Kampung Admiralty, Singapore (foreign)", "NTS"),
    ("A-01", "Site analysis I — sun, heat + wind", "1:400 / 1:150"),
    ("A-02", "Site analysis II — access, noise, drainage + zoning", "1:400"),
    ("D-01", "Massing development + options considered", "NTS"),
    ("A-03", "Comprehensive site plan", "1:100"),
    ("D-02", "Unit typology sheet", "1:75"),
    ("A-04", "Typical studio unit — furnished floor plan", "1:50"),
    ("A-05", "Ground floor plan — block + amenities", "1:100"),
    ("A-06", "Roof plan", "1:100"),
    ("A-07", "Sections A–A + B–B", "1:100"),
    ("A-08", "Elevations — south + north", "1:100"),
    ("A-09", "Elevations — east + west, pavilion", "1:100"),
    ("A-10", "Interior perspectives — studio unit", "NTS"),
    ("A-11", "Interior perspectives — shared spaces", "NTS"),
    ("M-01", "Physical model 1:100 — site base template", "1:100"),
    ("M-02", "Model cut sheet — block walls + plinth", "1:100"),
    ("M-03", "Model cut sheet — block roof (true shapes)", "1:100"),
    ("M-04", "Model cut sheet — pavilion, gatehouse, boundary", "1:100"),
]


def p01(path):
    s = Sheet(path, dict(number="P-01", title="COVER + DRAWING REGISTER",
                         subtitle="Minor Project 2 submission.", scale="—"))
    s.frame()
    photo(s, os.path.join(R, "courtyard.jpg"), 19, 112, 312, 175.5 - 6)
    # title band over the image bottom
    s.rect(19, 112, 312, 30, pen=None, fill=rgb("#1c1c1c"))
    s.text(26, 131, "N.U.N. STUDIO APARTMENTS", 9.0, "Sans-B", color=white)
    s.text(26, 122.5, "A housing prototype for NYSC members  ·  Abuja, Nigeria", 4.2, color=rgb("#e6e0d4"))
    s.text(26, 116, "Six studios, a shared courtyard and a common pavilion on a 750 m² plot — "
                    "single storey, raised plinth, shaded by deep verandas and hipped roofs.", 2.3,
           color=rgb("#bdb6a8"))
    s.text(324, 131, "ARC 201", 6.0, "Sans-B", anchor="r", color=rgb("#c8643f"))
    s.text(324, 123.5, "Architectural Design Studio I", 2.6, anchor="r", color=rgb("#e6e0d4"))
    s.text(324, 118.5, "Minor Project 2  ·  2026/27", 2.6, anchor="r", color=rgb("#e6e0d4"))
    # register
    s.text(19, 103, "DRAWING REGISTER", 3.0, "Sans-B")
    s.line(19, 101.4, 331, 101.4, "m")
    cols = [(19, "SHEET"), (36, "TITLE"), (128, "SCALE")]
    half = (len(REGISTER) + 1) // 2
    for blk in range(2):
        X = 19 + blk * 160
        y = 97.0
        for cx, t in cols:
            s.text(X + cx - 19, y, t, 1.7, "Sans-B", color=GREY)
        y -= 4.0
        for num, title, sc in REGISTER[blk * half:(blk + 1) * half]:
            s.text(X, y, num, 2.1, "Sans-B")
            s.text(X + 17, y, title, 2.0)
            s.text(X + 109, y, sc, 1.9, color=GREY)
            s.line(X, y - 1.3, X + 150, y - 1.3, "hair", LGREY)
            y -= 4.05
    s.text(19, 15.5, "All sheets A3. Print at 100% (actual size) — scales are exact. "
                     "Every drawing is generated from one shared model, so plans, sections, elevations "
                     "and perspectives agree.", 1.9, "Sans-I", color=GREY)
    y = s.notes_top - 4.2
    s.text(s.notes_x0, y, "PROJECT SUMMARY", 1.7, "Sans-B", color=GREY)
    y -= 3.6
    a = M.areas()
    for k, v in (("Client", "Nile University of Nigeria (N.U.N.)"),
                 ("Users", "NYSC corps members posted to the university"),
                 ("Site", "750 m² (30.0 x 25.0 m), urban Abuja; road on the south"),
                 ("Units", f"6 studios, {a['unit_net']:.1f} m² net each; Unit 6 accessible"),
                 ("Shared", "common room, laundry, accessible WC, courtyard pergola, bicycles, "
                            "security post"),
                 ("Coverage", f"{a['coverage'] * 100:.1f}% built / {100 - a['coverage'] * 100:.1f}% "
                              "landscape"),
                 ("Height", "single storey; FFL +0.450 (walk-up plinth)"),
                 ("Structure", "RC frame + sandcrete infill; timber trusses; long-span aluminium "
                               "hipped roofs")):
        s.text(s.notes_x0, y, k, 1.6, "Sans-B")
        y = s.para(s.notes_x0 + 14, y, v, 1.65, s.notes_w - 14) - 0.9
    s.save()


def p02(path):
    s = Sheet(path, dict(number="P-02", title="BRIEF, PROGRAMME + COMPLIANCE CHECK",
                         subtitle="What the brief asks for, and where each requirement is met.",
                         scale="—"))
    s.frame()
    s.text(19, 280, "COMPLIANCE CHECK", 3.0, "Sans-B")
    s.line(19, 278.4, 222, 278.4, "m")
    rows = [
        ("Brief §2 i", "4–6 studio units, choice justified", "6 units on one 4.2 m bay repeated; mirrored pairs "
         "share 3 wet-core walls; fits the 750 m² plot at 47.9% coverage", "A-05, D-01"),
        ("§A", "Ground floor only; elevated walk-up", "Single storey; FFL +0.450 on a raised plinth "
         "(3 risers)", "A-07"),
        ("§A iv", "Coverage 45–50% · landscape 50–55%", f"{M.areas()['coverage']*100:.1f}% built incl. shared "
         f"space · {100 - M.areas()['coverage']*100:.1f}% landscape", "A-03"),
        ("§B", "Living/sleeping, kitchenette, WC + shower, storage, shaded threshold",
         "Two-zone studio; 2.4 m kitchenette; wet-room bath; shelves + wardrobe + storage deck; "
         "2.4 m veranda threshold", "A-04, D-02"),
        ("§C", "At least 4 shared amenities", "5 provided: laundry, common room, pergola seating, "
         "bicycle shelter, security post", "A-03, A-05"),
        ("§D i", "Screened waste/refuse point", "Screened refuse enclosure by the vehicle gate, "
         "lifted out at the road edge", "A-03"),
        ("§D ii", "Fire/egress concept", "Every door opens to the veranda; escape both ways; tender "
         "access via the forecourt; assembly point", "A-02"),
        ("§D iii", "Step-free route to communal spaces", "1:12 ramp from the accessible bay; 1:20 to "
         "pavilion; accessible Unit 6 and WC", "A-05"),
        ("§E i", "Reduce heat gain; no exposed west glazing", "Long axis E–W; blank E/W walls; 2.4 m "
         "veranda; 600 eaves + hoods (computed)", "A-01, A-09"),
        ("§E ii", "Cross-ventilation, breezeways", "Single-loaded units with S + N windows; open-ended "
         "veranda; ridge vents", "A-01, A-04"),
        ("§E iii", "Shaded walkways, trees, semi-covered seating", "Covered veranda, pergola, 13 shade "
         "trees, canopy to the common room", "A-03, A-11"),
        ("§E iv", "Harmattan dust strategy", "N + E planted buffers, fly/dust screens, door-mat "
         "thresholds, perforated screens", "A-02"),
        ("§3", "Site analysis: sun, wind, access, noise/dust, drainage", "8 analysis panels incl. a "
         "computed sun path and shading check", "A-01, A-02"),
        ("§4", "Two case studies (local + foreign 15° N–15° S)", "Ngarannam (Borno) and Kampung "
         "Admiralty (1.4° N); 5 merits + 5 demerits each", "C-01, C-02"),
        ("§5", "Constructability, structure, loading", "RC frame, ring beam, strip footings; load "
         "path drawn and annotated", "A-05, A-07"),
        ("§6 A", "Site plan 1:100 with legend", "Included", "A-03"),
        ("§6 A", "Unit 1:50 furnished · block 1:100 · roof 1:100", "Included; roof hipped, not flat",
         "A-04 to A-06"),
        ("§6 A", "Sections ≥ 2 · elevations ≥ 4 · interior perspectives", "2 sections, 6 elevations, "
         "4 interior views", "A-07 to A-11"),
        ("§6 B", "Massing development · unit typology · physical model", "Massing axonometrics; 3 unit "
         "types; 1:100 model cutting templates", "D-01, D-02, M-01 to M-04"),
    ]
    y = 274.0
    cx = (19, 38, 92, 196)
    for k, t in enumerate(("REF", "REQUIREMENT", "HOW THE DESIGN MEETS IT", "SHEET")):
        s.text(cx[k], y, t, 1.6, "Sans-B", color=GREY)
    y -= 3.4
    for ref, req, how, sh in rows:
        s.c.setFillColor(GOOD)
        s.c.circle(cx[0] + 0.9, y + 0.6, 0.9, stroke=0, fill=1)
        s.text(cx[0] + 2.8, y, ref, 1.9, "Sans-B")
        y1 = s.para(cx[1], y, req, 2.1, 51)
        y2 = s.para(cx[2], y, how, 2.1, 101)
        s.text(cx[3], y, sh, 2.0, "Sans-B")
        y = min(y1, y2) - 0.9
        s.line(19, y + 1.6, 222, y + 1.6, "hair", LGREY)
        y -= 1.9
    # right column: users, concept, programme
    X, W = 230, 101
    s.text(X, 280, "USERS", 3.0, "Sans-B")
    s.line(X, 278.4, X + W, 278.4, "m")
    y = s.para(X, 274, "NYSC corps members posted to the university for their service year: "
               "mostly single graduates in their twenties, on a modest allowance, often new to "
               "Abuja. They need a secure, low-maintenance home that is cool without "
               "air-conditioning, has a place to study, and makes it easy to meet the other "
               "corps members.", 1.85, W) - 3
    s.text(X, y, "CONCEPT", 3.0, "Sans-B")
    s.line(X, y - 1.6, X + W, y - 1.6, "m")
    y = s.para(X, y - 5.6, "A shaded courtyard between a quiet row of studios and a busy "
               "pavilion on the road. One 4.2 m structural bay is repeated six times on a "
               "raised plinth under one hipped roof. Every studio opens onto a deep shared "
               "veranda (the threshold), looks south over the courtyard and breathes out to "
               "a planted garden strip on the north.", 1.85, W) - 3
    s.text(X, y, "PROGRAMME", 3.0, "Sans-B")
    s.line(X, y - 1.6, X + W, y - 1.6, "m")
    y -= 5.8
    rooms = GS.pav_rooms()
    a = M.areas()
    prog = [("Studio units (6 x net)", f"{6 * a['unit_net']:.1f} m²"),
            ("Veranda / shared walkway", f"{a['veranda_all']:.1f} m²"),
            ("Common room", f"{rooms['common'].area:.1f} m²"),
            ("Laundry", f"{rooms['laundry'].area:.1f} m²"),
            ("Accessible WC + store", f"{rooms['wc'].area + rooms['store'].area:.1f} m²"),
            ("Security post (gross)", f"{a['security']:.1f} m²"),
            ("Pergola · bicycles · refuse", f"{a['pergola'] + a['bikes'] + a['refuse']:.1f} m²"),
            ("Parking", "2 bays + 1 accessible"),
            ("Built + covered (coverage)", f"{a['built']:.1f} m²  ({a['coverage']*100:.1f}%)")]
    for n, v in prog:
        bold = n.startswith("Built")
        s.text(X, y, n, 1.85, "Sans-B" if bold else "Sans")
        s.text(X + W, y, v, 1.85, "Sans-B", anchor="r")
        s.line(X, y - 1.0, X + W, y - 1.0, "hair", LGREY)
        y -= 3.4
    y -= 3
    s.text(X, y, "WHY SIX UNITS", 3.0, "Sans-B")
    s.line(X, y - 1.6, X + W, y - 1.6, "m")
    s.para(X, y - 5.6, "Six 4.2 m bays (25.4 m) is the longest east–west block that fits the "
           "30 m frontage with 2.4 m side setbacks. Four or five units would leave the same "
           "fixed costs (pavilion, gate, drainage) over fewer homes; six pairs neatly into three "
           "mirrored wet cores. Coverage stays inside the 45–50% target.", 1.85, W)
    s.save()


if __name__ == "__main__":
    p01("out/P-01_cover.pdf")
    p02("out/P-02_brief_compliance.pdf")
