"""
Drawing kit: A3 sheet, shared title block, pens, hatches, dimensions and
symbols.  Paper units are millimetres; model units are metres.
"""
import math
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import Color, black, white
from shapely.geometry import Polygon, MultiPolygon, box, LineString
from shapely.ops import unary_union

_FD = "/usr/share/fonts/truetype/crosextra/"
pdfmetrics.registerFont(TTFont("Sans", _FD + "Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Sans-B", _FD + "Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans-I", _FD + "Carlito-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Sans-BI", _FD + "Carlito-BoldItalic.ttf"))

PAPER_W, PAPER_H = 420.0, 297.0
M_L, M_R, M_T, M_B = 15.0, 8.0, 8.0, 8.0          # frame margins
TB_W = 74.0                                         # title strip width
DRAW_X0, DRAW_Y0 = M_L + 4, M_B + 4
DRAW_X1, DRAW_Y1 = PAPER_W - M_R - TB_W - 4, PAPER_H - M_T - 4

# ---------------------------------------------------------------- pens ----
PEN = dict(x=0.70, h=0.50, m=0.35, t=0.25, f=0.18, xf=0.13, hair=0.09)

def rgb(h):
    h = h.lstrip("#")
    return Color(int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255)

INK = black
GREY = rgb("#8a8a8a")
LGREY = rgb("#bdbdbd")
POCHE = rgb("#2b2b2b")
POCHE50 = rgb("#d9d9d9")
GRASS = rgb("#e4ecd8")
GRASS_D = rgb("#9bb084")
TREE = rgb("#cfdcbf")
TREE_D = rgb("#6f8a5a")
PAVE = rgb("#f2eee6")
PAVE_D = rgb("#cfc6b4")
ASPH = rgb("#e2e2e2")
WATER = rgb("#dbe8f0")
ACCENT = rgb("#b5452b")        # analysis arrows / highlights
SUN = rgb("#d98c1f")
WIND = rgb("#2f6f9f")
DUST = rgb("#a77d4a")


class Sheet:
    """One A3 landscape sheet with frame + title block."""

    def __init__(self, path, info):
        self.path = path
        self.info = info
        self.c = canvas.Canvas(path, pagesize=(PAPER_W * mm, PAPER_H * mm))
        self.c.setTitle(f"{info['number']} {info['title']}")
        self.c.setAuthor("ARC 201 Studio")
        self.c.scale(mm, mm)
        self.c.setLineCap(0)
        self.c.setLineJoin(0)

    # ---------- primitives in paper mm ----------
    def pen(self, w, color=INK, dash=None):
        c = self.c
        if w is None:
            w = 0.1
        c.setLineWidth(PEN.get(w, w) if isinstance(w, str) else w)
        c.setStrokeColor(color)
        c.setDash(dash or [])

    def line(self, x1, y1, x2, y2, w="t", color=INK, dash=None):
        self.pen(w, color, dash)
        self.c.line(x1, y1, x2, y2)

    def rect(self, x, y, w, h, pen="t", fill=None, color=INK, dash=None):
        self.pen(pen, color, dash)
        if fill is not None:
            self.c.setFillColor(fill)
        self.c.rect(x, y, w, h, stroke=1 if pen else 0, fill=1 if fill is not None else 0)

    def text(self, x, y, s, size=2.2, font="Sans", anchor="l", color=INK, rot=0):
        c = self.c
        c.saveState()
        c.setFillColor(color)
        c.setFont(font, size)
        c.translate(x, y)
        if rot:
            c.rotate(rot)
        if anchor == "l":
            c.drawString(0, 0, s)
        elif anchor == "c":
            c.drawCentredString(0, 0, s)
        else:
            c.drawRightString(0, 0, s)
        c.restoreState()

    def tw(self, s, size, font="Sans"):
        return pdfmetrics.stringWidth(s, font, size)

    def wrap(self, s, size, width, font="Sans"):
        words, lines, cur = s.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if self.tw(t, size, font) <= width:
                cur = t
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, size, width, font="Sans", lead=1.25, color=INK):
        """Draws wrapped text downward from baseline y; returns next y."""
        for ln in self.wrap(s, size, width, font):
            self.text(x, y, ln, size, font, color=color)
            y -= size * lead
        return y

    # ---------- frame + title block ----------
    def frame(self):
        c = self.c
        self.rect(M_L, M_B, PAPER_W - M_L - M_R, PAPER_H - M_T - M_B, pen="h")
        x0 = PAPER_W - M_R - TB_W
        self.line(x0, M_B, x0, PAPER_H - M_T, "h")
        info = self.info
        W = TB_W
        top = PAPER_H - M_T
        pad = 3.0
        # institution
        y = top - 6
        self.text(x0 + pad, y, "NILE UNIVERSITY OF NIGERIA, ABUJA", 2.6, "Sans-B")
        y -= 3.4
        self.text(x0 + pad, y, "College of Environmental Sciences", 2.1)
        y -= 2.8
        self.text(x0 + pad, y, "Department of Architecture", 2.1)
        y -= 2.6
        self.line(x0, y, x0 + W, y, "t")
        y -= 4.2
        self.text(x0 + pad, y, "ARC 201  ·  ARCHITECTURAL DESIGN STUDIO I", 2.0, "Sans-B")
        y -= 3.0
        self.text(x0 + pad, y, "Minor Project 2  ·  2026/27 Session", 2.0)
        y -= 2.6
        self.line(x0, y, x0 + W, y, "t")
        y -= 3.6
        self.text(x0 + pad, y, "PROJECT", 1.6, "Sans-B", color=GREY)
        y -= 4.4
        self.text(x0 + pad, y, "N.U.N. STUDIO APARTMENTS", 3.6, "Sans-B")
        y -= 3.6
        self.text(x0 + pad, y, "ABUJA  —  Housing Prototype for NYSC Members", 2.2)
        y -= 3.0
        self.text(x0 + pad, y, "Client: N.U.N.    Site: 750 m²  (30.0 x 25.0 m)", 2.0)
        y -= 2.6
        self.line(x0, y, x0 + W, y, "t")
        y -= 3.6
        self.text(x0 + pad, y, "DRAWING", 1.6, "Sans-B", color=GREY)
        y -= 5.0
        for ln in self.wrap(info["title"], 4.2, W - 2 * pad, "Sans-B"):
            self.text(x0 + pad, y, ln, 4.2, "Sans-B")
            y -= 4.6
        if info.get("subtitle"):
            y = self.para(x0 + pad, y + 0.6, info["subtitle"], 2.1, W - 2 * pad) - 0.2
        y -= 0.8
        self.line(x0, y, x0 + W, y, "t")
        self.notes_top = y
        # bottom block
        yb = M_B
        h_num = 15
        self.line(x0, yb + h_num, x0 + W, yb + h_num, "h")
        self.text(x0 + pad, yb + 10.2, "SHEET", 1.6, "Sans-B", color=GREY)
        self.text(x0 + pad, yb + 3.4, info["number"], 8.5, "Sans-B")
        self.text(x0 + W - pad, yb + 10.2, info.get("of", ""), 1.8, anchor="r", color=GREY)
        self.text(x0 + W - pad, yb + 3.4, "A3", 4.0, "Sans-B", anchor="r", color=GREY)
        rows = [
            ("SCALE", info.get("scale", "AS SHOWN")),
            ("DATE", info.get("date", "NOVEMBER 2026")),
            ("STUDIO CRITICS", "Dr Opaluwa E.  ·  Arc. Adejumo A. S."),
            ("MATRIC NO.", info.get("matric", "____________________")),
            ("STUDENT", info.get("student", "____________________")),
        ]
        y = yb + h_num
        rh = 6.2
        for lab, val in rows:
            self.text(x0 + pad, y + 3.9, lab, 1.5, "Sans-B", color=GREY)
            self.text(x0 + pad, y + 1.3, val, 2.1)
            y += rh
            self.line(x0, y, x0 + W, y, "t")
        self.notes_bottom = y
        self.notes_x0 = x0 + pad
        self.notes_w = W - 2 * pad
        # dimension note
        self.text(x0 + pad, y + 1.6, "All dimensions in millimetres; levels in metres. Do not scale.",
                  1.55, "Sans-I", color=GREY)
        self.notes_bottom = y + 4.0

    def save(self):
        self.c.showPage()
        self.c.save()


# ------------------------------------------------------------------ View --
class View:
    """Maps model metres to paper mm at a given scale (1:scale)."""

    def __init__(self, sheet, scale, ox, oy, mx0=0.0, my0=0.0):
        self.s = sheet
        self.c = sheet.c
        self.scale = scale
        self.k = 1000.0 / scale
        self.ox, self.oy, self.mx0, self.my0 = ox, oy, mx0, my0

    def P(self, x, y):
        return self.ox + (x - self.mx0) * self.k, self.oy + (y - self.my0) * self.k

    def L(self, d):
        return d * self.k

    # -------- primitives in model coords --------
    def line(self, x1, y1, x2, y2, w="t", color=INK, dash=None):
        a, b = self.P(x1, y1), self.P(x2, y2)
        self.s.line(a[0], a[1], b[0], b[1], w, color, dash)

    def pline(self, pts, w="t", color=INK, dash=None, closed=False, fill=None):
        c = self.c
        self.s.pen(w, color, dash)
        p = c.beginPath()
        q = [self.P(*pt) for pt in pts]
        p.moveTo(*q[0])
        for pt in q[1:]:
            p.lineTo(*pt)
        if closed:
            p.close()
        if fill is not None:
            c.setFillColor(fill)
        c.drawPath(p, stroke=1 if w else 0, fill=1 if fill is not None else 0)

    def rect(self, x0, y0, x1, y1, w="t", fill=None, color=INK, dash=None):
        self.pline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w, color, dash, True, fill)

    def circle(self, x, y, r, w="t", fill=None, color=INK, dash=None):
        X, Y = self.P(x, y)
        self.s.pen(w, color, dash)
        if fill is not None:
            self.c.setFillColor(fill)
        self.c.circle(X, Y, self.L(r), stroke=1 if w else 0, fill=1 if fill is not None else 0)

    def arc(self, cx, cy, r, a0, a1, w="t", color=INK, dash=None):
        """arc from a0 to a1 degrees (ccw)."""
        X, Y = self.P(cx, cy)
        R = self.L(r)
        self.s.pen(w, color, dash)
        p = self.c.beginPath()
        p.arc(X - R, Y - R, X + R, Y + R, a0, a1 - a0)
        self.c.drawPath(p, stroke=1, fill=0)

    def text(self, x, y, s, size=2.2, font="Sans", anchor="l", color=INK, rot=0):
        X, Y = self.P(x, y)
        self.s.text(X, Y, s, size, font, anchor, color, rot)

    # -------- shapely --------
    def shape(self, g, w="t", fill=None, color=INK, dash=None):
        if g.is_empty:
            return
        geoms = [g] if isinstance(g, Polygon) else list(getattr(g, "geoms", []))
        c = self.c
        for poly in geoms:
            if not isinstance(poly, Polygon):
                continue
            self.s.pen(w, color, dash)
            p = c.beginPath()
            for ring in [poly.exterior] + list(poly.interiors):
                q = [self.P(*pt) for pt in ring.coords]
                p.moveTo(*q[0])
                for pt in q[1:]:
                    p.lineTo(*pt)
                p.close()
            if fill is not None:
                c.setFillColor(fill)
            c.drawPath(p, stroke=1 if w else 0, fill=1 if fill is not None else 0,
                       fillMode=0)

    def clip_shape(self, g):
        c = self.c
        p = c.beginPath()
        geoms = [g] if isinstance(g, Polygon) else list(g.geoms)
        for poly in geoms:
            for ring in [poly.exterior] + list(poly.interiors):
                q = [self.P(*pt) for pt in ring.coords]
                p.moveTo(*q[0])
                for pt in q[1:]:
                    p.lineTo(*pt)
                p.close()
        c.clipPath(p, stroke=0, fill=0, fillMode=0)

    def hatch(self, g, angle=45, spacing_mm=1.2, w="xf", color=INK, offset=0.0):
        """Parallel-line hatch inside shapely geometry (spacing on paper)."""
        if g.is_empty:
            return
        c = self.c
        c.saveState()
        self.clip_shape(g)
        x0, y0, x1, y1 = g.bounds
        X0, Y0 = self.P(x0, y0)
        X1, Y1 = self.P(x1, y1)
        cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
        R = math.hypot(X1 - X0, Y1 - Y0) / 2 + 2
        a = math.radians(angle)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx
        self.s.pen(w, color)
        n = int(R / spacing_mm) + 1
        for i in range(-n, n + 1):
            o = i * spacing_mm + offset
            px, py = cx + nx * o, cy + ny * o
            c.line(px - dx * R, py - dy * R, px + dx * R, py + dy * R)
        c.restoreState()

    def grid_fill(self, g, sx, sy, w="hair", color=GREY, x0=None, y0=None):
        """Tile/paving grid (model spacing) clipped to g."""
        c = self.c
        c.saveState()
        self.clip_shape(g)
        bx0, by0, bx1, by1 = g.bounds
        self.s.pen(w, color)
        gx = x0 if x0 is not None else bx0
        gy = y0 if y0 is not None else by0
        x = gx - math.ceil((gx - bx0) / sx) * sx
        while x <= bx1 + 1e-9:
            a, b = self.P(x, by0), self.P(x, by1)
            c.line(a[0], a[1], b[0], b[1])
            x += sx
        if sy:
            y = gy - math.ceil((gy - by0) / sy) * sy
            while y <= by1 + 1e-9:
                a, b = self.P(bx0, y), self.P(bx1, y)
                c.line(a[0], a[1], b[0], b[1])
                y += sy
        c.restoreState()

    def stipple(self, g, density=0.9, size=0.12, color=GRASS_D, seed=3):
        """Random dot stipple (paper density dots per mm2)."""
        import random
        rnd = random.Random(seed)
        c = self.c
        c.saveState()
        self.clip_shape(g)
        x0, y0, x1, y1 = g.bounds
        X0, Y0 = self.P(x0, y0)
        X1, Y1 = self.P(x1, y1)
        n = int((X1 - X0) * (Y1 - Y0) * density)
        c.setFillColor(color)
        for _ in range(n):
            c.circle(rnd.uniform(X0, X1), rnd.uniform(Y0, Y1), size, stroke=0, fill=1)
        c.restoreState()

    # -------- dimensions --------
    def dim_chain(self, pts, at, axis="x", ext_from=None, size=1.8, w="f",
                  fmt=None, side=1, tick=1.1, overshoot=1.4, gap=1.0, labels=None):
        """Chain dimension.  axis='x': pts are x-values, dim line at model y=at.
        ext_from: model coordinate (y for axis x) where extension lines start
        (gap applied).  side=+1 text above/left, -1 below/right."""
        s = self.s
        pts = list(pts)
        if axis == "x":
            Y = self.P(0, at)[1]
            X = [self.P(p, 0)[0] for p in pts]
            E = self.P(0, ext_from)[1] if ext_from is not None else None
            s.line(X[0] - overshoot, Y, X[-1] + overshoot, Y, w)
            for xx in X:
                if E is not None:
                    d = 1 if Y > E else -1
                    s.line(xx, E + d * gap, xx, Y + d * overshoot, w)
                s.line(xx - tick * 0.7, Y - tick * 0.7, xx + tick * 0.7, Y + tick * 0.7, "m")
            for i in range(len(pts) - 1):
                v = (pts[i + 1] - pts[i]) * 1000
                t = labels[i] if labels else (fmt(v) if fmt else f"{int(math.floor(v + 0.5 + 1e-6)):d}")
                mid = (X[i] + X[i + 1]) / 2
                span = X[i + 1] - X[i]
                tw = s.tw(t, size)
                yoff = 0.8 if side > 0 else -(size + 0.2)
                if tw + 0.8 > span:   # stagger small dims
                    yoff = (0.8 + size + 0.3) if (i % 2) else 0.8
                    if side < 0:
                        yoff = -yoff - size + 0.6
                s.text(mid, Y + yoff, t, size, anchor="c")
        else:
            X = self.P(at, 0)[0]
            Yv = [self.P(0, p)[1] for p in pts]
            E = self.P(ext_from, 0)[0] if ext_from is not None else None
            s.line(X, Yv[0] - overshoot, X, Yv[-1] + overshoot, w)
            for yy in Yv:
                if E is not None:
                    d = 1 if X > E else -1
                    s.line(E + d * gap, yy, X + d * overshoot, yy, w)
                s.line(X - tick * 0.7, yy - tick * 0.7, X + tick * 0.7, yy + tick * 0.7, "m")
            for i in range(len(pts) - 1):
                v = (pts[i + 1] - pts[i]) * 1000
                t = labels[i] if labels else (fmt(v) if fmt else f"{int(math.floor(v + 0.5 + 1e-6)):d}")
                mid = (Yv[i] + Yv[i + 1]) / 2
                span = Yv[i + 1] - Yv[i]
                tw = s.tw(t, size)
                xoff = -0.8 if side > 0 else (size + 0.2)
                if tw + 0.8 > span:
                    xoff = -(0.8 + size + 0.3) if (i % 2) else -0.8
                    if side < 0:
                        xoff = -xoff + size - 0.6
                s.text(X + xoff, mid, t, size, anchor="c", rot=90)

    # -------- symbols --------
    def grid_bubble(self, x, y, label, r_mm=3.0, size=2.6):
        X, Y = self.P(x, y)
        s = self.s
        s.pen("t")
        self.c.setFillColor(white)
        self.c.circle(X, Y, r_mm, stroke=1, fill=1)
        s.text(X, Y - size * 0.35, label, size, "Sans-B", anchor="c")

    def grid_line(self, x0, y0, x1, y1):
        self.line(x0, y0, x1, y1, "xf", GREY, dash=[6, 1.2, 1, 1.2])

    def level(self, x, y, label, size=1.9, note=""):
        """Plan level marker: crossed circle + text."""
        X, Y = self.P(x, y)
        s, c = self.s, self.c
        r = 1.3
        s.pen("f")
        c.setFillColor(white)
        c.circle(X, Y, r, stroke=1, fill=1)
        c.setFillColor(INK)
        p = c.beginPath()
        p.moveTo(X, Y); p.arc(X - r, Y - r, X + r, Y + r, 0, 90); p.close()
        p.moveTo(X, Y); p.arc(X - r, Y - r, X + r, Y + r, 180, 90); p.close()
        c.drawPath(p, stroke=0, fill=1)
        s.text(X + r + 0.8, Y - size * 0.35, label, size, "Sans-B")
        if note:
            s.text(X + r + 0.8, Y - size * 0.35 - size * 1.15, note, size * 0.85, color=GREY)

    def sec_level(self, x, y, label, size=1.9, left=False, note=""):
        """Section/elevation level: filled triangle on a short line."""
        X, Y = self.P(x, y)
        s, c = self.s, self.c
        L = 14
        x1 = X - L if left else X + L
        s.line(X, Y, x1, Y, "f")
        tx = x1 if not left else x1
        c.setFillColor(INK)
        p = c.beginPath()
        p.moveTo(tx, Y); p.lineTo(tx - 1.2, Y + 1.8); p.lineTo(tx + 1.2, Y + 1.8); p.close()
        c.drawPath(p, stroke=0, fill=1)
        a = "r" if left else "l"
        s.text(tx + (1.8 if not left else -1.8), Y + 0.5, label, size, "Sans-B", anchor=a)
        if note:
            s.text(tx + (1.8 if not left else -1.8), Y - size * 0.9, note, size * 0.85,
                   anchor=a, color=GREY)

    def section_mark(self, x0, y0, x1, y1, label, sheet_ref="", look=1, size=2.6):
        """Section cut line with end bubbles; arrows point to view direction.
        look=+1 -> left normal of (x0,y0)->(x1,y1)."""
        s, c = self.s, self.c
        A, B = self.P(x0, y0), self.P(x1, y1)
        dx, dy = B[0] - A[0], B[1] - A[1]
        Ln = math.hypot(dx, dy)
        ux, uy = dx / Ln, dy / Ln
        nx, ny = -uy * look, ux * look
        # dashed thick cut line stubs at ends + thin dash through
        s.line(A[0], A[1], B[0], B[1], "f", INK, dash=[8, 1.5, 1.5, 1.5])
        for P, sgn in ((A, 1), (B, -1)):
            s.line(P[0], P[1], P[0] + ux * 7 * sgn, P[1] + uy * 7 * sgn, "x")
            # bubble
            bx, by = P[0] - ux * 4.2 * sgn, P[1] - uy * 4.2 * sgn
            s.pen("t")
            c.setFillColor(white)
            c.circle(bx, by, 3.2, stroke=1, fill=1)
            s.text(bx, by - size * 0.35, label, size, "Sans-B", anchor="c")
            # arrow triangle pointing in view direction
            c.setFillColor(INK)
            p = c.beginPath()
            tx, ty = bx + nx * 3.2, by + ny * 3.2
            p.moveTo(bx + nx * 6.0, by + ny * 6.0)
            p.lineTo(tx + ux * 2.4, ty + uy * 2.4)
            p.lineTo(tx - ux * 2.4, ty - uy * 2.4)
            p.close()
            c.drawPath(p, stroke=0, fill=1)
            if sheet_ref:
                s.text(bx - nx * 4.6, by - ny * 4.6 - 0.6, sheet_ref, 1.5, anchor="c", color=GREY)

    def north_arrow_at(self, X, Y, r=7.0, rot=0.0):
        north_arrow(self.s, X, Y, r, rot)

    def tag(self, x, y, label, size=1.7, shape="hex"):
        """Door/window tag."""
        X, Y = self.P(x, y)
        s, c = self.s, self.c
        w = max(s.tw(label, size, "Sans-B") + 1.6, 4.0)
        h = size + 1.4
        s.pen("f")
        c.setFillColor(white)
        if shape == "hex":
            p = c.beginPath()
            p.moveTo(X - w / 2, Y); p.lineTo(X - w / 2 + 0.9, Y + h / 2)
            p.lineTo(X + w / 2 - 0.9, Y + h / 2); p.lineTo(X + w / 2, Y)
            p.lineTo(X + w / 2 - 0.9, Y - h / 2); p.lineTo(X - w / 2 + 0.9, Y - h / 2); p.close()
            c.drawPath(p, stroke=1, fill=1)
        else:
            c.roundRect(X - w / 2, Y - h / 2, w, h, 0.6, stroke=1, fill=1)
        s.text(X, Y - size * 0.35, label, size, "Sans-B", anchor="c")

    def tree(self, x, y, r, seed=0, fill=TREE, edge=TREE_D, w="f"):
        """Plan tree: soft lobed canopy + trunk."""
        import random
        rnd = random.Random(seed)
        n = 22
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r * (0.9 + 0.1 * math.sin(i * 2.7 + seed) + rnd.uniform(-0.03, 0.03))
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        self.pline(pts, w, edge, closed=True, fill=fill)
        for i in range(5):
            a = 2 * math.pi * (i / 5 + rnd.random() * 0.1)
            self.line(x, y, x + 0.55 * r * math.cos(a), y + 0.55 * r * math.sin(a), "hair", edge)
        self.circle(x, y, 0.06 * r + 0.05, "hair", fill=edge, color=edge)

    def shrub(self, x, y, r, seed=0):
        self.circle(x, y, r, "hair", fill=GRASS, color=GRASS_D)
        self.circle(x, y, r * 0.55, "hair", color=GRASS_D)


def north_arrow(s, X, Y, r=7.0, rot=0.0):
    c = s.c
    c.saveState()
    c.translate(X, Y)
    c.rotate(rot)
    s.pen("t")
    c.setFillColor(white)
    c.circle(0, 0, r, stroke=1, fill=0)
    p = c.beginPath()
    p.moveTo(0, r * 1.05); p.lineTo(r * 0.36, -r * 0.62); p.lineTo(0, -r * 0.32); p.close()
    c.setFillColor(INK)
    c.drawPath(p, stroke=1, fill=1)
    p = c.beginPath()
    p.moveTo(0, r * 1.05); p.lineTo(-r * 0.36, -r * 0.62); p.lineTo(0, -r * 0.32); p.close()
    c.setFillColor(white)
    c.drawPath(p, stroke=1, fill=1)
    c.restoreState()
    s.text(X, Y + r + 1.6, "N", 3.0, "Sans-B", anchor="c")


def scale_bar(s, X, Y, scale, metres, step, h=1.6, label=True):
    """Alternating block scale bar from paper point X,Y (bottom-left)."""
    k = 1000.0 / scale
    n = int(round(metres / step))
    for i in range(n):
        s.rect(X + i * step * k, Y, step * k, h, pen="f",
               fill=INK if i % 2 == 0 else white)
    for i in range(n + 1):
        v = i * step
        t = f"{v:g}"
        s.text(X + i * step * k, Y + h + 0.9, t, 1.7, anchor="c")
    s.text(X + n * step * k + 2.2, Y + h + 0.9, "m", 1.7)
    if label:
        s.text(X, Y - 2.6, f"SCALE 1:{scale}", 1.8, "Sans-B")


def view_title(s, X, Y, title, scale=None, num=None, size=3.4):
    """Drawing title under a view: bubble number + title + scale, underlined."""
    c = s.c
    x = X
    if num is not None:
        s.pen("t")
        c.setFillColor(white)
        c.circle(X + 3.6, Y + 1.1, 3.6, stroke=1, fill=0)
        s.text(X + 3.6, Y + 0.1, str(num), 2.8, "Sans-B", anchor="c")
        x = X + 9.5
    s.text(x, Y, title, size, "Sans-B")
    tw = s.tw(title, size, "Sans-B")
    s.line(x, Y - 1.4, x + tw, Y - 1.4, "h")
    if scale:
        s.text(x, Y - 4.6, f"SCALE 1:{scale}" if isinstance(scale, int) else scale, 2.0)


def notes_block(s, items, size=1.85, title=None, gap=1.2, y=None, numbered=True):
    """Writes numbered notes into the title-strip notes area; returns y."""
    x, w = s.notes_x0, s.notes_w
    y = (s.notes_top - 4.2) if y is None else y
    if title:
        s.text(x, y, title, 1.7, "Sans-B", color=GREY)
        y -= size * 1.6
    for i, it in enumerate(items, 1):
        lead = f"{i}." if numbered else "–"
        s.text(x, y, lead, size, "Sans-B")
        y = s.para(x + 3.4, y, it, size, w - 3.4)
        y -= gap * 0.6
    return y


def paper_arrow(s, pts, w=0.5, color=INK, head=2.2, dash=None, both=False):
    """Polyline arrow in paper mm with filled head at the last point."""
    c = s.c
    s.pen(w, color, dash)
    p = c.beginPath()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    c.drawPath(p, stroke=1, fill=0)
    ends = [(pts[-2], pts[-1])] + ([(pts[1], pts[0])] if both else [])
    for a, b in ends:
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        c.setFillColor(color)
        s.pen(0.1, color)
        q = c.beginPath()
        q.moveTo(b[0] + ux * 0.4, b[1] + uy * 0.4)
        q.lineTo(b[0] - ux * head + nx * head * 0.45, b[1] - uy * head + ny * head * 0.45)
        q.lineTo(b[0] - ux * head - nx * head * 0.45, b[1] - uy * head - ny * head * 0.45)
        q.close()
        c.drawPath(q, stroke=0, fill=1)


def view_arrow(v, pts, w=0.5, color=INK, head=2.2, dash=None, both=False):
    paper_arrow(v.s, [v.P(*p) for p in pts], w, color, head, dash, both)


def panel_title(s, X, Y, num, title, sub=None):
    c = s.c
    s.pen("t")
    c.setFillColor(INK)
    c.circle(X + 2.6, Y + 0.9, 2.6, stroke=0, fill=1)
    s.text(X + 2.6, Y + 0.05, str(num), 2.4, "Sans-B", anchor="c", color=white)
    s.text(X + 7.0, Y, title, 2.9, "Sans-B")
    if sub:
        s.text(X + 7.0, Y - 3.4, sub, 1.85, color=GREY)


def legend_item(s, X, Y, kind, label, color=INK, size=1.8, w=0.5, dash=None, fill=None):
    """kind: 'line' | 'arrow' | 'box' | 'dot'"""
    if kind == "line":
        s.line(X, Y + 0.6, X + 7, Y + 0.6, w, color, dash)
    elif kind == "arrow":
        paper_arrow(s, [(X, Y + 0.6), (X + 7, Y + 0.6)], w, color, 1.6, dash)
    elif kind == "box":
        s.rect(X, Y - 0.6, 7, 2.6, pen="f", fill=fill or color, color=INK if fill else color)
    elif kind == "dot":
        s.c.setFillColor(color)
        s.c.circle(X + 3.5, Y + 0.6, 1.0, stroke=0, fill=1)
    s.text(X + 9, Y, label, size)
