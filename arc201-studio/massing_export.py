"""Massing-development scenes (clay axonometrics) built from model.py."""
import json
import model as M
import scene_export as SE
import solar as SO

F, WP = M.LV_FFL, M.LV_WALLPLATE
AXON = dict(ortho=True, dir=[205, 36], center=[15.0, 11.5, 1.0], size=47, clay=True, bg="#ffffff",
            shadow_size=32, sun=SE.sun(SO.SOLSTICE_DEC, 15.0), exposure=1.05, ao=False)


def base(OUT_reset=True):
    SE.OUT.clear()
    SE.bx(-14, -12, -0.06, 44, 38, -0.02, "ground")
    SE.bx(-6, -M.VERGE - M.ROAD_W, -0.02, 36, -M.VERGE, 0.0, "plaster")          # road (clay)
    SE.bx(0, 0, -0.02, M.SITE_W, M.SITE_D, 0.0, "grass")
    t = 0.12
    for (a, b, c, d) in ((0, 0, t, M.SITE_D), (0, M.SITE_D - t, M.SITE_W, M.SITE_D),
                         (M.SITE_W - t, 0, M.SITE_W, M.SITE_D), (0, 0, M.SITE_W, t)):
        SE.bx(a, b, 0, c, d, 0.35, "plaster")


def bar_mass(mat="accent"):
    SE.bx(M.BAR_X0, M.BAR_Y0, 0, M.BAR_X1, M.BAR_Y1, WP, mat)


def units(split_mat="plaster"):
    SE.bx(M.BAR_X0, M.PLINTH_Y0, 0, M.BAR_X1, M.BAR_Y1, F, "plaster")
    for i in range(1, M.N_UNITS + 1):
        x0, x1 = M.GRID_X[i - 1] + 0.04, M.GRID_X[i] - 0.04
        SE.bx(x0, M.BAR_Y0, F, x1, M.BAR_Y1, WP, split_mat)
        # wet core marker (mirrored pairs meet on grids 2, 4, 6)
        a = SE.U(i, M.BATH_U0, M.BATH_V0); b = SE.U(i, M.IR, M.IB)
        SE.bx(min(a[0], b[0]), M.BAR_Y1 - 0.02, F + 0.4, max(a[0], b[0]), M.BAR_Y1 + 0.05, WP - 0.4, "accent2")
        a = SE.U(i, 3.4875, 0); b = SE.U(i, M.IR, 0)
        SE.bx(min(a[0], b[0]), M.BAR_Y0 - 0.05, F + 0.4, max(a[0], b[0]), M.BAR_Y0 + 0.02, WP - 0.4, "accent2")


def veranda_roof(roof_mat="accent"):
    A = M.GRID_Y["A"]
    for x in M.GRID_X:
        SE.bx(x - M.COL / 2, A - M.COL / 2, F, x + M.COL / 2, A + M.COL / 2, WP, "plaster")
    SE.bx(M.BAR_X0, A - M.COL / 2, WP - M.RING_BEAM, M.BAR_X1, A + M.COL / 2, WP, "plaster")
    n0 = len(SE.OUT)
    SE.roof_hip(*M.roof_bar(), WP, spring=(M.BAR_X0, A - M.COL / 2, M.BAR_X1, M.BAR_Y1))
    for o in SE.OUT[n0:]:
        o["mat"] = roof_mat


def pavilion_mass(mat="accent"):
    zwp = M.LV_PAV + 3.15
    SE.bx(M.PAV_X0, M.PAV_Y0, 0, M.PAV_X1, M.PAV_Y1, zwp, mat)
    for x in M.PAV_GX:
        y = M.PAV_GY[2]
        SE.bx(x - 0.11, y - 0.11, 0, x + 0.11, y + 0.11, zwp, mat)
    n0 = len(SE.OUT)
    SE.roof_hip(*M.roof_pav(), zwp, spring=(M.PAV_X0, M.PAV_Y0, M.PAV_X1, M.PAV_GY[2] + M.COL / 2))
    for o in SE.OUT[n0:]:
        o["mat"] = mat
    sx0, sy0, sx1, sy1 = M.SEC
    SE.bx(sx0, sy0, 0, sx1, sy1, 2.6, mat)


def dump(name, view_extra=None):
    v = dict(AXON)
    v.update(view_extra or {})
    json.dump(dict(objects=list(SE.OUT), views={"axon": v}), open(f"render/{name}.json", "w"))


def build():
    # 1 site + setbacks: buildable zone
    base()
    SE.bx(2.25, 2.0, 0, 27.75, 22.6, 0.06, "accent")
    dump("massing_1")
    # 2 one bar, long axis E-W, pushed north
    base(); bar_mass()
    dump("massing_2")
    # 3 six repeatable units, mirrored wet cores
    base(); units("plaster")
    dump("massing_3")
    # 4 veranda + hipped roof (shade)
    base(); units("plaster"); veranda_roof("accent")
    dump("massing_4")
    # 5 pavilion + gatehouse on the road side -> courtyard
    base(); units("plaster"); veranda_roof("plaster"); pavilion_mass("accent")
    dump("massing_5")
    # 6 final: full model in clay
    SE.build("render/scene.json")
    full = json.load(open("render/scene.json"))
    def inside(o):
        pts = []
        for k in ("min", "max", "c"):
            if k in o:
                pts.append(o[k][:2])
        for k in ("shape", "pts"):
            if k in o:
                pts += [p[:2] for p in o[k]]
        return all(-2.0 <= p[0] <= 32.0 and -3.0 <= p[1] <= 27.0 for p in pts)
    full["objects"] = [o for o in full["objects"] if inside(o)]
    SE.OUT.clear()
    SE.bx(-14, -12, -0.06, 44, 38, -0.02, "ground")
    SE.bx(-6, -M.VERGE - M.ROAD_W, -0.02, 36, -M.VERGE, 0.0, "plaster")
    full["objects"] += SE.OUT
    v = dict(AXON); v.update(hide=["ground_far"])
    full["views"]["axon"] = v
    json.dump(full, open("render/massing_6.json", "w"))


if __name__ == "__main__":
    build()
    print("ok")
