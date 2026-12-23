"""Cue times c are seconds from the start of each scene, one per spoken line."""
from kit import *


def backdrop(g, t):
    g.bg()
    stars(g, t, 0.55)
    chip(g, "SUPPORT   /   EXAMPLE DATA")


def question(g, t, c, D, d):
    backdrop(g, t)
    g.text("Average wait", CX, 275, 62)
    g.text(f"{d['mean']} minutes", CX, 445, 148, GOLD, prog(t, 0.3))
    g.blob(540, 696, 77, HAIKU, t, prog(t, c[1]), mood="o")
    g.text("Is that typical?", 1090, 690, 75, TEXT, prog(t, c[1]))


def tickets(g, t, c, D, d):
    backdrop(g, t)
    g.text("How long did each person wait?", CX, 211, 66)
    for i, minutes in enumerate(d["minutes"]):
        y = 346 + 110 * i
        x = 495
        last = i == len(d["minutes"]) - 1
        color = GOLD if last else HAIKU
        g.blob(385, y, 36, color, t, prog(t, 0.3 + i * 0.18), seed=i, mood="o" if last else "smile")
        p = prog(t, c[2] + 0.28 if last else c[1] + i * 0.16, 0.85)
        width = 930 * minutes / max(d["minutes"]) * p
        if width > 1:
            g.box(x, y - 22, width, 44, color, r=min(width / 2, 14))
        g.text(f"{minutes} min", x + width + 30, y, 44, color, p, align="l")


def middle(g, t, c, D, d):
    backdrop(g, t)
    g.text("One queue, three answers", CX, 230, 72)
    for i, (label, value, color) in enumerate([
        ("Average", d["mean"], TEXT),
        ("Median", d["median"], HAIKU),
        ("Longest", max(d["minutes"]), GOLD),
    ]):
        x = 440 + i * 520
        a = prog(t, c[i] - 0.25)
        g.box(x - 233, 354, 466, 310, BG2, a, r=36)
        g.text(label, x, 442, 50, color, a)
        g.text(f"{value} min", x, 560, 87, color, a)
    g.text("Show the typical wait and the worst case.", CX, 785, 54, TEXT, prog(t, c[2]))


SCENE_FUNCS = dict(question=question, tickets=tickets, middle=middle)
