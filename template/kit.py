"""Shared scene helpers for explainer videos (from Episodes 3 and 7). Import with: from kit import *"""
import math
import numpy as np
from gfx import *

CX, CY = W / 2, H / 2 - 40  # visual centre (subtitles live at the bottom)

def win(t, a, b, fi=0.5, fo=0.5):
    """Alpha for an element visible from a to b."""
    if t < a or t > b + fo:
        return 0.0
    return min(ease((t - a) / fi) if fi > 0 else 1.0, 1.0 - ease((t - b) / fo) if fo > 0 else 1.0)


def chip(g, s, a=1.0, c=GOLD, y=70):
    g.label(s, CX, y, 34, fill=BG2, c=c, a=a, stroke=c)


def stars(g, t, a=1.0, n=90):
    r = rng(7)
    for i in range(n):
        x, y, s = r.random() * W, r.random() * H * 0.75, r.random()
        tw = 0.55 + 0.45 * math.sin(t * (0.8 + s) + i)
        g.circle(x, y, 1.2 + s * 1.8, (1, 1, 0.95), a * 0.5 * tw)


def fmt(v, d=2):
    s = f"{abs(v):.{d}f}"
    return ("+" if v >= 0 else "−") + s


# ------------------------------------------------------------ data prep (cached)

def btc_coin(g, x, y, r, a=1.0):
    if r <= 1 or a <= 0:
        return
    g.circle(x, y + r * 0.06, r * 1.02, (0, 0, 0), a * 0.3)
    g.circle(x, y, r, dark(BTCC, 0.15), a)
    g.circle(x, y, r * 0.86, BTCC, a)
    g.text("B", x, y + r * 0.03, r * 1.15, (1, 0.97, 0.9), a, shadow=False)
    for sx in (-0.13, 0.11):
        g.line([(x + sx * r, y - r * 0.62), (x + sx * r, y - r * 0.46)], (1, 0.97, 0.9), a, max(2, r * 0.08))
        g.line([(x + sx * r, y + r * 0.50), (x + sx * r, y + r * 0.64)], (1, 0.97, 0.9), a, max(2, r * 0.08))


def coin(g, x, y, r, a=1.0, label="$", c=GOLD):
    g.circle(x, y, r, dark(c, 0.15), a)
    g.circle(x, y, r * 0.84, c, a)
    g.text(label, x, y + 1, r * 0.9, dark(c, 0.55), a, shadow=False)


def lock(g, x, y, s, c=GOLD, a=1.0):
    """Padlock icon centred on x,y, body width 2s."""
    g.cr.new_path()
    g.cr.arc(x, y - s * 0.35, s * 0.62, math.pi, 2 * math.pi)
    g.col(c, a)
    g.cr.set_line_width(s * 0.22)
    g.cr.stroke()
    g.line([(x - s * 0.62, y - s * 0.35), (x - s * 0.62, y - s * 0.1)], c, a, s * 0.22)
    g.line([(x + s * 0.62, y - s * 0.35), (x + s * 0.62, y - s * 0.1)], c, a, s * 0.22)
    g.box(x - s, y - s * 0.15, 2 * s, s * 1.4, c, a, r=s * 0.2)
    g.circle(x, y + s * 0.45, s * 0.2, dark(c, 0.6), a)


def vault(g, x, y, r, a=1.0, open_=0.0, t=0.0):
    """Round vault door; open_ 0..1 swings it aside and shows light."""
    if a <= 0:
        return
    cr = g.cr
    g.circle(x, y, r * 1.12, (0.18, 0.2, 0.26), a)
    if open_ > 0:
        g.circle(x, y, r * 1.0, (0.10, 0.11, 0.16), a * open_)
        g.circle(x, y, r * 1.6, (1.0, 0.9, 0.5), a * open_ * 0.10)
        g.text("2024 – 2026", x, y, r * 0.24, GOLD, a * open_, shadow=False)
    cr.save()
    cr.translate(x - open_ * r * 1.25, y)
    cr.scale(1 - open_ * 0.75, 1)
    g.circle(0, 0, r, (0.46, 0.5, 0.58), a)
    g.ring(0, 0, r * 0.82, (0.3, 0.33, 0.4), a, 6)
    rot = open_ * 3
    for k in range(6):
        ang = rot + k * math.pi / 3
        g.line([(math.cos(ang) * r * 0.12, math.sin(ang) * r * 0.12), (math.cos(ang) * r * 0.55, math.sin(ang) * r * 0.55)], (0.25, 0.27, 0.33), a, 12)
    g.circle(0, 0, r * 0.16, (0.3, 0.33, 0.4), a)
    for k in range(10):
        ang = k * math.pi / 5
        g.circle(math.cos(ang) * r * 0.92, math.sin(ang) * r * 0.92, r * 0.035, (0.32, 0.35, 0.42), a)
    cr.restore()


def dice(g, x, y, s, a=1.0, face=5, rot=0.0):
    cr = g.cr
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    g.box(-s, -s, 2 * s, 2 * s, (0.95, 0.95, 0.98), a, r=s * 0.3)
    pips = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
            5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[face]
    for px_, py_ in pips:
        g.circle(px_ * s * 0.5, py_ * s * 0.5, s * 0.17, BG, a)
    cr.restore()



def arrow_r(g, x1, x2, y, c=DIM, a=1.0):
    g.arrow(x1, y, x2, y, c, a, lw=4, head=16)


def card(g, x, y, w, h, a=1.0, stroke=None, fill=BG2):
    g.box(x, y, w, h, fill, a * 0.95, r=20, stroke=stroke, sa=a * 0.8, lw=3)


