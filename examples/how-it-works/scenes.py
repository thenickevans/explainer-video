"""A wall of text becomes a short film. Times are relative to each spoken line."""
from kit import *
from functools import lru_cache
from pathlib import Path
import json
import soundfile as sf


@lru_cache
def waveform():
    build = Path(__file__).parent / "build"
    tl = json.loads((build / "timeline.json").read_text())
    sc = next(item for item in tl["scenes"] if item["id"] == "sync")
    with sf.SoundFile(build / "voice.wav") as voice:
        voice.seek(round(sc["start"] * voice.samplerate))
        samples = voice.read(round(sc["dur"] * voice.samplerate))
    peaks = np.array([np.max(np.abs(chunk)) for chunk in np.array_split(samples, 118)])
    return peaks / max(peaks.max(), .001)



def start(g, t, tag, title):
    g.bg()
    stars(g, t, .5)
    chip(g, tag, y=88)
    g.text(title, CX, 225, 76)


def panel(g, x, y, w, h, a=1, color=FAINT):
    g.box(x, y, w, h, BG2, a, r=32, stroke=color, sa=.55*a, lw=2)


def wall(g, t, c, D, d):
    start(g, t, "CLAUDE CODE   /   CODEX", "Why are customers waiting?")
    panel(g, 210, 345, 960, 478)
    g.text("Response time analysis", 280, 405, 40, HAIKU, align="l")
    for i in range(12):
        a = prog(t, .7+i*.55, .35)
        y = 467 + 28*i
        if i in (3, 4, 5):
            g.box(265, y-7, 842, 26, GOLD, prog(t, c[2])*(.2+.09*math.sin(t*3)), r=6)
        g.box(280, y, [785, 730, 490, 745, 782, 604][i%6], 10, DIM, .77*a, r=5)
    g.blob(1470, 590, 135, HAIKU, t, mood="flat" if t>c[1] else "smile", look=(-.7,.1))
    g.text("Again?", 1470, 376, 58, GOLD, prog(t, c[2]))
    g.text("What did we learn?", 1470, 805, 42, TEXT, prog(t, c[3]))


def origin(g, t, c, D, d):
    start(g, t, "THE ORIGIN", "From a wall of text to a movie")
    panel(g, 220, 355, 455, 378)
    for i in range(9):
        g.box(275, 413+i*33, 330 if i%3!=2 else 221, 13, DIM, .8, r=6)
    a = prog(t, c[1])
    g.arrow(753, 545, 985, 545, GOLD, a)
    panel(g, 1060, 355, 640, 378, a, HAIKU)
    g.blob(1380, 515, 95, HAIKU, t, a, mood="smile")
    g.line([(1120,670),(1640,670)], FAINT, a, 9)
    g.line([(1120,670),(1120+520*prog(t,c[1],D-c[1]),670)], GOLD, a, 9)
    g.text("Dark canvas   +   soft music", 1380, 794, 40, HAIKU, prog(t,c[2]))
    g.label("Saved as a skill", 445, 795, 39, c=GOLD, a=prog(t,c[3]))


def brief(g, t, c, D, d):
    start(g, t, "THE REQUEST", "Stay in the same conversation")
    panel(g, 250, 352, 1420, 442)
    for i, (label, text) in enumerate([
            ("Context", "Use the analysis we just finished."),
            ("Audience", "Make a video for the support team."),
            ("Decision", "Which tickets should we investigate?")]):
        a = prog(t, c[i])
        y = 450 + i*122
        g.text(label, 345, y, 41, HAIKU, a, align="l")
        g.text(text, 676, y, 46, GOLD if i==2 else TEXT, a, align="l")
    g.text("One decision gives the story a focus.", CX, 864, 41, GOLD, prog(t,c[3]))


def tickets(g, t, c, D, d):
    start(g, t, "FICTIONAL SUPPORT TICKETS", f"Average wait   ·   {d['average']} minutes")
    for i, v in enumerate(d["waits"]):
        y = 361 + i*100
        last = i==4
        color = GOLD if last else HAIKU
        p = prog(t, c[2] if last else c[1]+1.8+i*.5, .9)
        g.blob(350, y, 35, color, t, seed=i, mood="o" if last else "smile")
        w = 1000*v/max(d["waits"])*p
        if w>1:
            g.box(470, y-22, w, 44, color, r=min(13,w/2))
        g.text(f"{v} min", 500+w, y, 43, color, p, align="l")
    g.text(f"Median   ·   {d['middle']} min", 1120, 426, 56, HAIKU, prog(t,c[3]))
    g.text("Cause of delay   ·   unknown", 1120, 535, 46, GOLD, prog(t,c[4]))


def story(g, t, c, D, d):
    start(g, t, "THE STORYBOARD", "What to say, what to show, when")
    for i, (label, detail) in enumerate([
            ("Set up", "The average"), ("Reveal", "The long wait"), ("Follow up", "What caused it?")]):
        x = 405+555*i
        a = prog(t, [0,c[1],c[2]][i])
        panel(g,x-238,360,476,433,a)
        g.text(label,x,435,42,HAIKU,a)
        if i==0:
            g.text(f"{d['average']} min", x, 570, 86, TEXT,a)
        elif i==1:
            for j,v in enumerate(d["waits"]):
                g.box(x-161,509+28*j,320*v/max(d["waits"]),16,GOLD if j==4 else HAIKU,a,r=5)
        else:
            g.blob(x,578,73,GOLD,t,a,mood="o")
        g.text(detail,x,712,42,TEXT,a)


def sync(g, t, c, D, d):
    start(g, t, "UNDER THE HOOD", "The voice sets the timing")
    panel(g, 195, 343, 1530, 475)
    stages = [("Voice", "Kokoro"), ("Timing", "Line starts"), ("Frames", "Python"), ("Movie", "FFmpeg")]
    for i,(what,how) in enumerate(stages):
        x=420+i*360
        a=prog(t,c[i])
        g.text(what,x,437,44,HAIKU,a)
        g.text(how,x,507,36,TEXT,a)
        if i:
            g.arrow(x-224,471,x-141,471,DIM,a)
    for i in range(118):
        x=260+12*i
        h=4+47*waveform()[i]
        g.line([(x,646-h),(x,646+h)],HAIKU,prog(t,.4+i*.025),6)
    for i in range(4):
        x=260+1404*c[i]/D
        g.line([(x,567),(x,778)],TEXT,.7*prog(t,c[1]),3)
    w=1404*prog(t,c[2]+3,2.1)
    if w>1:
        g.box(260,730,w,27,GOLD,r=min(10,w/2))
    x=260+1404*t/D
    g.line([(x,566),(x,780)],GOLD,1,5)
    g.circle(x,566,9,GOLD)


def check(g, t, c, D, d):
    start(g, t, "THE LIMIT", "A smooth voice can sound certain")
    for i, (label, detail, color) in enumerate([
            ("Observed", f"One wait took {max(d['waits'])} minutes.", GOOD),
            ("Unknown", "What caused the delay?", GOLD)]):
        a=prog(t,0.3 if i==0 else c[2])
        x=565+790*i
        panel(g,x-360,370,720,390,a,color)
        g.blob(x,485,62,color,t,a,mood="o" if i else "smile")
        g.text(label,x,608,54,color,a)
        g.text(detail,x,690,42,TEXT,a)
    g.text("Check the original records.",CX,853,43,DIM,prog(t,c[1]))


def ask(g, t, c, D, d):
    start(g, t, "EXPLAINER VIDEO", "Try this in your next conversation")
    g.blob(352, 571, 112, HAIKU, t, mood="big")
    panel(g, 556, 352, 1165, 460)
    for i,line in enumerate(["Make me a short explainer.","Show me the evidence.","What’s still uncertain?","What should I check next?"]):
        a=prog(t,[.8,c[2],c[2]+2.6,c[3]][i])
        g.text(line,646,439+95*i,53,GOLD if i==3 else TEXT,a,align="l")


SCENE_FUNCS = {fn.__name__:fn for fn in (wall,origin,brief,tickets,story,sync,check,ask)}
