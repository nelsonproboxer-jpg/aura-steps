"""A-10 / A-11  Interior perspectives (rendered from the same model)."""
import json, math, os
from shapely.geometry import box
import model as M
import geom as G
import geom_site as GS
import solar as SO
from s_cases import photo
from cad import (Sheet, View, INK, GREY, LGREY, ACCENT, SUN, white, rgb, north_arrow)

R = os.path.join(os.path.dirname(__file__), "out", "renders")
VIEWS = json.load(open(os.path.join(os.path.dirname(__file__), "render", "scene.json")))["views"]


def cone(v, name, label, length=3.2, color=ACCENT):
    vw = VIEWS[name]
    ex, ey = vw["eye"][0], vw["eye"][1]
    tx, ty = vw["target"][0], vw["target"][1]
    a = math.atan2(ty - ey, tx - ex)
    half = math.radians(vw["fov"] / 2)
    p1 = (ex + length * math.cos(a - half), ey + length * math.sin(a - half))
    p2 = (ex + length * math.cos(a + half), ey + length * math.sin(a + half))
    v.pline([(ex, ey), p1, p2], 0.3, color, closed=True, fill=rgb("#f6d9cf"))
    v.circle(ex, ey, 0.18 if v.scale <= 200 else 0.5, "f", fill=color, color=color)
    X, Y = v.P(ex, ey)
    s = v.s
    s.c.setFillColor(white); s.pen("f", color)
    s.c.circle(X - 2.2, Y - 2.2, 1.9, stroke=1, fill=1)
    s.text(X - 2.2, Y - 2.85, label, 1.8, "Sans-B", anchor="c", color=color)


def hhmm(t):
    return f"{int(t):02d}:{int(round((t - int(t)) * 60)):02d}"


def view_caption(s, x, y, num, title, sub):
    s.c.setFillColor(INK)
    s.c.circle(x + 2.6, y + 0.9, 2.6, stroke=0, fill=1)
    s.text(x + 2.6, y + 0.05, str(num), 2.4, "Sans-B", anchor="c", color=white)
    s.text(x + 7.0, y, title, 3.0, "Sans-B")
    s.text(x + 7.0, y - 3.6, sub, 1.9, color=GREY)


def swatches(s, x, y, items, w=150):
    s.text(x, y, "MATERIALS", 2.2, "Sans-B")
    s.line(x, y - 1.2, x + w, y - 1.2, "hair", LGREY)
    y -= 5.2
    col2 = x + w / 2 + 2
    for k, (c, t) in enumerate(items):
        xx = x if k % 2 == 0 else col2
        if k % 2 == 0 and k:
            y -= 6.4
        s.rect(xx, y - 1.0, 6, 4.4, pen="f", fill=c)
        s.para(xx + 8, y + 1.6, t, 1.7, w / 2 - 12)
    return y - 6


def unit_key(s, X, Y):
    """Key plan of Unit 3 at 1:150 with camera cones for views 1 + 2."""
    i = M.TYPICAL_UNIT
    gx0, gx1 = M.GRID_X[i - 1], M.GRID_X[i]
    v = View(s, 150, ox=X, oy=Y, mx0=gx0 - 0.3, my0=M.PLINTH_Y0 - 0.2)
    clip = box(gx0 - 0.3, M.PLINTH_Y0 - 0.2, gx1 + 0.3, M.BAR_Y1 + 0.2)
    G.draw_bar_plan(v, 150, clip=clip, detail=False)
    cone(v, "living", "1", 3.6)
    cone(v, "sleeping", "2", 2.6)
    s.text(X, Y - 4.0, "KEY PLAN — UNIT 3, 1:150", 1.7, "Sans-B", color=GREY)
    return v


def sheet_a10(path):
    s = Sheet(path, dict(number="A-10", title="INTERIOR PERSPECTIVES — STUDIO UNIT",
                         subtitle="Rendered from the same 3D model as the drawings; sun positions "
                                  "computed for Abuja.", scale="NTS (perspective)"))
    s.frame()
    lv, sl = VIEWS["living"], VIEWS["sleeping"]
    photo(s, os.path.join(R, "living.jpg"), 19, 106, 312, 175.5)
    view_caption(s, 19, 99.5, 1, "LIVING / STUDY — looking south to the veranda and courtyard",
                 f"21 December, {hhmm(16.67)} solar time: low winter sun lights the veranda floor; "
                 "the window and door stay in shade")
    photo(s, os.path.join(R, "sleeping.jpg"), 19, 14, 136, 76.5)
    view_caption(s, 160, 86.0, 2, "SLEEPING ZONE — looking north",
                 "21 December, 10:00: soft, glare-free north light at the bedhead")
    tx = 160
    y = 75.5
    for head, body in (
        ("ATMOSPHERE", "A calm, light studio: pale render and tiled floor, warm timber joinery, "
                       "terracotta and indigo textiles (an adire-style rug and wall art)."),
        ("SHADING", "The 2.4 m veranda keeps the south glazing in shade; sunlight lands on the "
                    "veranda floor, not on the desk. Rear windows get only indirect north light."),
        ("SPACE", "One room in two zones. The storage divider (shelves to the living side, "
                  "wardrobe to the bed side) separates day from night without a door."),
    ):
        s.text(tx, y, head, 2.0, "Sans-B")
        y = s.para(tx, y - 3.0, body, 1.8, 82) - 1.6
    swatches(s, 247, 85.0, [
        (rgb("#ded8cd"), "600x600 porcelain floor tiles"),
        (rgb("#efeae1"), "Render, off-white paint (reflects heat)"),
        (rgb("#a8744a"), "Hardwood desk, shelves, bed"),
        (rgb("#c9a67c"), "Light timber wardrobe + cabinets"),
        (rgb("#b5603e"), "Terracotta upholstery"),
        (rgb("#22406e"), "Indigo adire-style textiles"),
        (rgb("#3d3c3a"), "Bronze aluminium frames + fly screens"),
        (rgb("#f6f4ef"), "PVC ceiling at 3.0 m + ceiling fan"),
    ], w=84)
    unit_key(s, s.notes_x0 + 16, s.notes_top - 95)
    north_arrow(s, s.notes_x0 + s.notes_w - 5, s.notes_top - 14, 3.2)
    y = s.notes_top - 103
    for t in ("Views are generated from the same model file as sheets A-03 to A-09: walls, "
              "openings, furniture and levels are identical.",
              "Lighting: computed sun direction for 9.08° N, sky light, and soft light from each "
              "window opening; no artificial lighting is switched on.",
              "Camera positions are shown on the key plan (eye height 1.45–1.50 m above FFL)."):
        y = s.para(s.notes_x0, y, t, 1.65, s.notes_w) - 1.0
    s.save()


def site_key(s, X, Y):
    v = View(s, 500, ox=X, oy=Y, mx0=0, my0=0)
    fp = G.footprints()
    v.rect(0, 0, M.SITE_W, M.SITE_D, "f", dash=[2, 0.8])
    for k in ("veranda", "canopy"):
        v.shape(fp[k], "hair", fill=rgb("#efefef"))
    for k in ("bar", "pavilion", "security"):
        v.shape(fp[k], "f", fill=rgb("#cfcfcf"))
    cone(v, "common", "3", 6.0)
    cone(v, "veranda", "4", 8.0)
    s.text(X, Y - 4.0, "KEY PLAN — SITE, 1:500", 1.7, "Sans-B", color=GREY)


def sheet_a11(path):
    s = Sheet(path, dict(number="A-11", title="INTERIOR PERSPECTIVES — SHARED SPACES",
                         subtitle="Common room and the shaded veranda: where residents meet.",
                         scale="NTS (perspective)"))
    s.frame()
    photo(s, os.path.join(R, "common.jpg"), 19, 106, 312, 175.5)
    view_caption(s, 19, 99.5, 3, "COMMON ROOM — looking north through the glazed doors to the courtyard",
                 "21 December, 15:00: courtyard and pergola in sun; the room is lit from the north "
                 "glazing and high road-side windows")
    photo(s, os.path.join(R, "veranda.jpg"), 19, 14, 136, 76.5)
    view_caption(s, 160, 86.0, 4, "VERANDA — the shared walkway, looking east",
                 "21 December, 09:00: morning sun casts column and screen shadows")
    tx = 160
    y = 75.5
    for head, body in (
        ("ATMOSPHERE", "The common room opens fully to the courtyard: lounge, study table and tea "
                       "counter under ceiling fans, with the pergola and studios beyond."),
        ("SHADING", "Its own 1.2 m canopy and the hipped roof shade the glazing; the blank west "
                    "wall and high south windows keep out afternoon sun and road noise."),
        ("THRESHOLDS", "On the veranda, each front door has a bench and a door-mat zone; "
                       "perforated block screens give privacy, filter dust and let air through."),
    ):
        s.text(tx, y, head, 2.0, "Sans-B")
        y = s.para(tx, y - 3.0, body, 1.8, 82) - 1.6
    swatches(s, 247, 85.0, [
        (rgb("#cdb89a"), "Veranda tiles, sand colour, non-slip"),
        (rgb("#d9d1c3"), "Perforated (honeycomb) sandcrete screens"),
        (rgb("#efece5"), "PVC soffit boards to veranda"),
        (rgb("#5e3d27"), "Hardwood pergola + benches"),
        (rgb("#2f6e6a"), "Teal upholstery, common room"),
        (rgb("#9a4a33"), "Terracotta long-span roof"),
        (rgb("#cfcac0"), "Concrete paving slabs 600x300"),
        (rgb("#86a056"), "Lawn + shade trees"),
    ], w=84)
    site_key(s, s.notes_x0 + 4, s.notes_top - 72)
    north_arrow(s, s.notes_x0 + s.notes_w - 5, s.notes_top - 14, 3.2)
    y = s.notes_top - 80
    for t in ("Same model as the drawings: pavilion openings, canopy, pergola, trees and the "
              "residential block are placed exactly as on A-03, A-05 and A-09.",
              "Sun positions are computed for Abuja (9.08° N) for the stated date and solar time.",
              "Camera positions are shown on the key plan."):
        y = s.para(s.notes_x0, y, t, 1.65, s.notes_w) - 1.0
    s.save()


if __name__ == "__main__":
    sheet_a10("out/A-10_perspectives_unit.pdf")
    sheet_a11("out/A-11_perspectives_shared.pdf")
