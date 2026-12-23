"""Small drawing kit on pycairo: easing, text, blobs, charts."""
import math, cairo, random

W, H = 1920, 1080
FONT = "Avenir Next"

BG = (0.055, 0.075, 0.125)
BG2 = (0.09, 0.115, 0.18)
TEXT = (0.94, 0.95, 0.98)
DIM = (0.58, 0.63, 0.74)
FAINT = (0.30, 0.34, 0.45)
HAIKU = (0.52, 0.78, 0.98)
COACH = (0.86, 0.48, 0.35)
GOOD = (0.42, 0.86, 0.56)
BAD = (0.96, 0.40, 0.40)
GOLD = (1.0, 0.80, 0.32)
M1C = (0.68, 0.56, 0.98)
SLATE = (0.62, 0.66, 0.74)  # neutral grey-blue
ISL = {"warm": (1.0, 0.62, 0.36), "rigorous": (0.42, 0.64, 1.0), "wild": (0.92, 0.42, 0.82), "trader": (0.42, 0.84, 0.56)}
ISL_NAME = {"warm": "Warm", "rigorous": "Rigorous", "wild": "Wild", "trader": "Ex-trader"}


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def eout(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def spring(x):
    """0..1 with a small overshoot, for pop-in."""
    x = clamp(x)
    if x >= 1:
        return 1.0
    return 1 - math.exp(-6 * x) * math.cos(9 * x)


def prog(t, a, d=0.6):
    return ease((t - a) / d) if d > 0 else (1.0 if t >= a else 0.0)


def lerp(a, b, x):
    return a + (b - a) * x


def mix(c1, c2, x):
    return tuple(lerp(a, b, x) for a, b in zip(c1, c2))


def light(c, k=0.35):
    return mix(c, (1, 1, 1), k)


def dark(c, k=0.35):
    return mix(c, (0, 0, 0), k)


class G:
    def __init__(self, cr):
        self.cr = cr

    # ---------- basics
    def col(self, c, a=1.0):
        self.cr.set_source_rgba(c[0], c[1], c[2], a)

    def bg(self, c=BG):
        cr = self.cr
        g = cairo.RadialGradient(W / 2, H * 0.42, 100, W / 2, H / 2, W * 0.75)
        g.add_color_stop_rgb(0, *light(c, 0.05))
        g.add_color_stop_rgb(1, *dark(c, 0.35))
        cr.set_source(g)
        cr.paint()

    def rrect(self, x, y, w, h, r):
        cr = self.cr
        r = min(r, w / 2, h / 2)
        cr.new_sub_path()
        cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
        cr.close_path()

    def box(self, x, y, w, h, fill, a=1.0, r=18, stroke=None, sa=1.0, lw=3):
        self.rrect(x, y, w, h, r)
        self.col(fill, a)
        if stroke:
            self.cr.fill_preserve()
            self.col(stroke, sa)
            self.cr.set_line_width(lw)
            self.cr.stroke()
        else:
            self.cr.fill()

    def circle(self, x, y, r, c, a=1.0):
        self.cr.arc(x, y, max(r, 0.01), 0, 2 * math.pi)
        self.col(c, a)
        self.cr.fill()

    def ring(self, x, y, r, c, a=1.0, lw=3):
        self.cr.new_path()
        self.cr.arc(x, y, max(r, 0.01), 0, 2 * math.pi)
        self.col(c, a)
        self.cr.set_line_width(lw)
        self.cr.stroke()

    def line(self, pts, c, a=1.0, lw=4, dash=None):
        cr = self.cr
        cr.new_path()
        for i, (x, y) in enumerate(pts):
            (cr.move_to if i == 0 else cr.line_to)(x, y)
        self.col(c, a)
        cr.set_line_width(lw)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.set_dash(dash or [])
        cr.stroke()
        cr.set_dash([])

    def arrow(self, x1, y1, x2, y2, c, a=1.0, lw=5, head=18):
        self.line([(x1, y1), (x2, y2)], c, a, lw)
        ang = math.atan2(y2 - y1, x2 - x1)
        cr = self.cr
        cr.move_to(x2, y2)
        cr.line_to(x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45))
        cr.line_to(x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45))
        cr.close_path()
        self.col(c, a)
        cr.fill()

    # ---------- text
    def font(self, size, bold=True):
        self.cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        self.cr.set_font_size(size)

    def tw(self, s, size, bold=True):
        self.font(size, bold)
        return self.cr.text_extents(s).x_advance

    def text(self, s, x, y, size=48, c=TEXT, a=1.0, align="c", bold=True, shadow=True):
        if a <= 0.003 or not s:
            return
        cr = self.cr
        self.font(size, bold)
        ext = cr.text_extents(s)
        fe = cr.font_extents()
        w = ext.x_advance
        dx = {"c": -w / 2, "l": 0, "r": -w}[align]
        by = y + (fe[0] - fe[1]) / 2  # vertical centre on y
        if shadow:
            cr.move_to(x + dx + 2, by + 3)
            cr.set_source_rgba(0, 0, 0, 0.35 * a)
            cr.show_text(s)
        cr.move_to(x + dx, by)
        self.col(c, a)
        cr.show_text(s)
        return w

    def wrap(self, s, maxw, size, bold=True):
        words = s.split()
        lines, cur = [], ""
        for w_ in words:
            nxt = (cur + " " + w_).strip()
            if self.tw(nxt, size, bold) <= maxw or not cur:
                cur = nxt
            else:
                lines.append(cur)
                cur = w_
        if cur:
            lines.append(cur)
        return lines

    def para(self, s, x, y, maxw, size=44, c=TEXT, a=1.0, align="c", lh=1.25, bold=True):
        ls = self.wrap(s, maxw, size, bold)
        y0 = y - (len(ls) - 1) * size * lh / 2
        for i, l in enumerate(ls):
            self.text(l, x, y0 + i * size * lh, size, c, a, align, bold)
        return len(ls)

    def label(self, s, x, y, size=34, fill=BG2, c=TEXT, a=1.0, pad=18, stroke=None):
        w = self.tw(s, size)
        self.box(x - w / 2 - pad, y - size * 0.75, w + 2 * pad, size * 1.5, fill, a * 0.92, r=size * 0.5, stroke=stroke, sa=a)
        self.text(s, x, y, size, c, a, shadow=False)

    # ---------- blob character
    def blob(self, x, y, r, c, t=0.0, a=1.0, mood="smile", look=(0, 0), seed=0, glasses=False, sleep=False,
             squash=0.0, crown=False, gray=0.0, eyes=True, shadow=True):
        if a <= 0.003 or r <= 0.5:
            return
        cr = self.cr
        c = mix(c, (0.42, 0.44, 0.50), gray)
        bob = math.sin(t * 2.1 + seed * 1.7) * r * 0.03
        y = y + bob
        if shadow:
            cr.save()
            cr.translate(x, y + r * 0.95)
            cr.scale(1, 0.22)
            cr.arc(0, 0, r * 0.9, 0, 2 * math.pi)
            cr.restore()
            cr.set_source_rgba(0, 0, 0, 0.28 * a)
            cr.fill()
        n = 60
        cr.new_path()
        for k in range(n + 1):
            th = 2 * math.pi * k / n
            rr = r * (1 + 0.035 * math.sin(3 * th + t * 2.0 + seed) + 0.022 * math.sin(5 * th - t * 1.4 + seed * 2.3))
            px = x + rr * math.cos(th) * (1 + squash)
            py = y + rr * math.sin(th) * (1 - squash)
            if math.sin(th) > 0:
                py = y + (py - y) * 0.86
            (cr.move_to if k == 0 else cr.line_to)(px, py)
        cr.close_path()
        gr = cairo.RadialGradient(x - r * 0.35, y - r * 0.45, r * 0.1, x, y, r * 1.15)
        gr.add_color_stop_rgba(0, *light(c, 0.45), a)
        gr.add_color_stop_rgba(0.55, *c, a)
        gr.add_color_stop_rgba(1, *dark(c, 0.25), a)
        cr.set_source(gr)
        cr.fill_preserve()
        cr.set_source_rgba(*dark(c, 0.45), a * 0.6)
        cr.set_line_width(max(1.5, r * 0.035))
        cr.stroke()
        # highlight
        cr.save()
        cr.translate(x - r * 0.38, y - r * 0.5)
        cr.rotate(-0.6)
        cr.scale(1, 0.55)
        cr.arc(0, 0, r * 0.18, 0, 2 * math.pi)
        cr.restore()
        cr.set_source_rgba(1, 1, 1, 0.35 * a)
        cr.fill()
        if not eyes:
            return
        ex, ey, er = r * 0.30, y - r * 0.10, r * 0.19
        if sleep:
            for sx in (-1, 1):
                cr.new_path()
                cr.arc(x + sx * ex, ey, er * 0.7, 0.15 * math.pi, 0.85 * math.pi)
                cr.set_source_rgba(0.1, 0.1, 0.15, a)
                cr.set_line_width(max(1.5, r * 0.05))
                cr.stroke()
        else:
            ph = (t * 0.9 + seed * 0.37) % 4.3
            blink = 1.0 if ph > 0.14 else abs(ph - 0.07) / 0.07
            blink = max(blink, 0.08)
            for sx in (-1, 1):
                cr.save()
                cr.translate(x + sx * ex, ey)
                cr.scale(1, blink)
                cr.arc(0, 0, er, 0, 2 * math.pi)
                cr.restore()
                cr.set_source_rgba(1, 1, 1, a)
                cr.fill()
                if blink > 0.3:
                    lx, ly = look
                    self.circle(x + sx * ex + lx * er * 0.45, ey + ly * er * 0.45, er * 0.52, (0.08, 0.08, 0.12), a)
                    self.circle(x + sx * ex + lx * er * 0.45 - er * 0.18, ey + ly * er * 0.45 - er * 0.2, er * 0.16, (1, 1, 1), a * 0.9)
        # mouth
        my = y + r * 0.28
        cr.new_path()
        cr.set_line_width(max(1.5, r * 0.05))
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_source_rgba(0.1, 0.1, 0.15, a)
        if mood == "smile":
            cr.arc(x, my - r * 0.12, r * 0.2, 0.2 * math.pi, 0.8 * math.pi)
            cr.stroke()
        elif mood == "big":
            cr.arc(x, my - r * 0.1, r * 0.24, 0, math.pi)
            cr.close_path()
            cr.fill()
        elif mood == "sad":
            cr.arc(x, my + r * 0.18, r * 0.18, 1.2 * math.pi, 1.8 * math.pi)
            cr.stroke()
        elif mood == "o":
            cr.arc(x, my, r * 0.09, 0, 2 * math.pi)
            cr.fill()
        elif mood == "flat":
            cr.move_to(x - r * 0.13, my)
            cr.line_to(x + r * 0.13, my)
            cr.stroke()
        if glasses:
            for sx in (-1, 1):
                cr.new_path()
                cr.arc(x + sx * ex, ey, er * 1.35, 0, 2 * math.pi)
                cr.set_source_rgba(0.1, 0.1, 0.15, a)
                cr.set_line_width(max(2, r * 0.06))
                cr.stroke()
            cr.move_to(x - ex + er * 1.35, ey)
            cr.line_to(x + ex - er * 1.35, ey)
            cr.stroke()
        if crown:
            self.crown(x, y - r * 1.02, r * 0.55, a)

    def crown(self, x, y, s, a=1.0):
        cr = self.cr
        cr.new_path()
        cr.move_to(x - s, y)
        cr.line_to(x - s, y - s * 0.7)
        cr.line_to(x - s * 0.5, y - s * 0.3)
        cr.line_to(x, y - s * 0.9)
        cr.line_to(x + s * 0.5, y - s * 0.3)
        cr.line_to(x + s, y - s * 0.7)
        cr.line_to(x + s, y)
        cr.close_path()
        self.col(GOLD, a)
        cr.fill()

    def bubble(self, x, y, w, h, tx, ty, fill=(0.97, 0.97, 1.0), a=1.0):
        """Speech bubble with box centred at x,y and a tail pointing to tx,ty."""
        cr = self.cr
        self.rrect(x - w / 2, y - h / 2, w, h, 26)
        self.col(fill, a)
        cr.fill()
        bx = clamp(tx, x - w / 2 + 40, x + w / 2 - 40)
        by = y + h / 2 if ty > y else y - h / 2
        cr.move_to(bx - 22, by)
        cr.line_to(tx, ty)
        cr.line_to(bx + 22, by)
        cr.close_path()
        cr.fill()

    def stamp(self, s, x, y, size, c, a=1.0, rot=-0.18, k=1.0):
        if a <= 0:
            return
        cr = self.cr
        cr.save()
        cr.translate(x, y)
        cr.rotate(rot)
        cr.scale(k, k)
        w = self.tw(s, size)
        self.rrect(-w / 2 - 30, -size * 0.75, w + 60, size * 1.5, 16)
        self.col(c, a)
        cr.set_line_width(10)
        cr.stroke()
        self.text(s, 0, 0, size, c, a, shadow=False)
        cr.restore()

    # ---------- charts
    def axes(self, x0, y0, x1, y1, a=1.0, zero=None, ylabels=None, xlabels=None, ymin=0, ymax=1):
        """Plot frame. Returns mapping function (vx, vy) -> pixel."""
        def m(vx, vy, xmin=0, xmax=1):
            return (x0 + (vx - xmin) / (xmax - xmin) * (x1 - x0), y1 - (vy - ymin) / (ymax - ymin) * (y1 - y0))
        self.line([(x0, y0), (x0, y1), (x1, y1)], FAINT, a, 3)
        if zero is not None and ymin < 0 < ymax:
            yz = y1 - (0 - ymin) / (ymax - ymin) * (y1 - y0)
            self.line([(x0, yz), (x1, yz)], DIM, a * 0.6, 2, dash=[10, 10])
        for v, s in (ylabels or []):
            yy = y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)
            self.text(s, x0 - 16, yy, 26, DIM, a, "r", shadow=False)
        for v, s in (xlabels or []):
            self.text(s, x0 + v * (x1 - x0), y1 + 30, 26, DIM, a, "c", shadow=False)
        return m

    def curve(self, vals, x0, y0, x1, y1, vmin, vmax, c, a=1.0, upto=1.0, lw=5, start=0.0, end=1.0, glow=True):
        n = len(vals)
        if n < 2 or upto <= 0:
            return None
        k = max(2, int(n * clamp(upto)))
        pts = []
        for i in range(k):
            fx = start + (end - start) * i / (n - 1)
            pts.append((x0 + fx * (x1 - x0), y1 - (vals[i] - vmin) / (vmax - vmin) * (y1 - y0)))
        if glow:
            self.line(pts, c, a * 0.18, lw * 3.2)
        self.line(pts, c, a, lw)
        return pts[-1]


def rng(seed):
    return random.Random(seed)


# ---------- Episode 3 (Bitcoin) additions
MONO = "Menlo"
BTCC = (0.97, 0.62, 0.22)
GPC = (0.36, 0.82, 0.74)      # tribe 1: formulas, no AI
HKC = HAIKU                   # tribe 2: Claude Haiku islands
NNC = M1C                     # tribe 3: neural nets
TEAMC = (0.86, 0.88, 0.95)
TRIBE = {"GP": GPC, "LLM": HKC, "NEURO": NNC, "ENSEMBLE": TEAMC}
TRIBE_NAME = {"GP": "Formula (no AI)", "LLM": "Haiku", "NEURO": "Neural", "ENSEMBLE": "Team of 3"}
ISL3 = {"macro": (1.0, 0.62, 0.36), "onchain": (0.42, 0.64, 1.0), "flows": (0.92, 0.42, 0.82), "chartist": (0.42, 0.84, 0.56)}
ISL3_NAME = {"macro": "Macro", "onchain": "On-chain", "flows": "Derivatives", "chartist": "Chartist"}


def mono(g, s, x, y, size=28, c=TEXT, a=1.0, align="c"):
    """Text in a monospace font (for formulas)."""
    if a <= 0.003:
        return
    cr = g.cr
    cr.select_font_face(MONO, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    ext = cr.text_extents(s)
    fe = cr.font_extents()
    dx = {"c": -ext.x_advance / 2, "l": 0, "r": -ext.x_advance}[align]
    cr.move_to(x + dx, y + (fe[0] - fe[1]) / 2)
    g.col(c, a)
    cr.show_text(s)
    return ext.x_advance
