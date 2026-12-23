"""Render the explainer. Usage:
  python render.py still 12.5 80 ...   -> build/still_<t>.png
  python render.py sheet [0.6]           -> build/sheet.png, one still per scene
  python render.py video                -> build/frames.mp4 (no audio), then mux.py adds the sound
"""
import os, sys, json, math, re, subprocess
from multiprocessing import Pool
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from gfx import *
import scenes as S
from narration import OUT_NAME, SUBFIX

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
FPS = 30
TL = json.load(open(os.path.join(B, "timeline.json")))
DATA = json.load(open(os.path.join(B, "data.json")))


def chunks_for(cue):
    """Split one narration line into subtitle chunks with times."""
    text, st, du = cue["text"], cue["gstart"], cue["dur"]
    for a, b in SUBFIX:
        text = text.replace(a, b)
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for p in parts:
        if len(p) <= 84:
            out.append(p)
            continue
        words = p.split()
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 > 70 and cur:
                out.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            out.append(cur)
    tot = sum(len(p) + 6 for p in out)
    res, t = [], st
    for p in out:
        d = du * (len(p) + 6) / tot
        res.append((t, t + d, p))
        t += d
    return res


SUBS = []
for sc in TL["scenes"]:
    for cue in sc["cues"]:
        SUBS.extend(chunks_for(cue))


# Let captions linger only until the next one starts.
SUBS = [(a, min(b + 0.25, SUBS[i+1][0] if i+1 < len(SUBS) else TL["total"]), s)
        for i, (a, b, s) in enumerate(SUBS)]


def write_srt():
    def ts(x):
        h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
        return f"{h:02d}:{m:02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    with open(os.path.join(HERE, OUT_NAME + ".srt"), "w") as f:
        for i, (a, b, s) in enumerate(SUBS, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{s}\n\n")


def draw_subs(g, T):
    for a, b, s in SUBS:
        if a <= T < b:
            al = min(1.0, (T - a + 0.05) / 0.12, (b - T) / 0.12)
            lines = g.wrap(s, 1500, 40, bold=True)
            y0 = 1010 - (len(lines) - 1) * 50
            wmax = max(g.tw(l, 40) for l in lines)
            g.box(W / 2 - wmax / 2 - 26, y0 - 38, wmax + 52, 50 * len(lines) + 26, (0.02, 0.03, 0.06), 0.62 * al, r=16)
            for k, l in enumerate(lines):
                g.text(l, W / 2, y0 + k * 50, 40, (1, 1, 1), al, shadow=False)
            break


def scene_at(T):
    for sc in TL["scenes"]:
        if sc["start"] <= T < sc["start"] + sc["dur"]:
            return sc
    return TL["scenes"][-1]


def frame(T, surf=None):
    surf = surf or cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    g = G(cr)
    sc = scene_at(T)
    t = T - sc["start"]
    D = sc["dur"]
    c = [q["start"] for q in sc["cues"]]
    cr.save()
    S.SCENE_FUNCS[sc["id"]](g, t, c, D, DATA)
    cr.restore()
    fade = max(0.0, 1 - t / 0.35, 1 - (D - t) / 0.35)
    if fade > 0:
        g.col(BG, min(1, fade))
        cr.paint()
    if os.environ.get("CAPTIONS", "on") == "on":
        draw_subs(g, T)
    return surf


def render_chunk(args):
    i, f0, f1 = args
    out = os.path.join(B, "seg", f"seg_{i:04d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-threads", "2", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-tune", "animation", out],
                         stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for f in range(f0, f1):
        frame(f / FPS, surf)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"FFmpeg failed for segment {i}")
    return out


if __name__ == "__main__":
    os.nice(10)  # the machine is shared with other jobs
    if sys.argv[1] == "still":
        for x in sys.argv[2:]:
            T = float(x)
            frame(T).write_to_png(os.path.join(B, f"still_{T:07.2f}.png"))
            print(os.path.join(B, f"still_{T:07.2f}.png"))
    elif sys.argv[1] == "sheet":
        # one still at the middle of each scene, tiled 4 wide -> build/sheet.png (for a quick visual check)
        tiles = []
        for sc in TL["scenes"]:
            T = sc["start"] + sc["dur"] * float(sys.argv[2] if len(sys.argv) > 2 else 0.6)
            tiles.append((sc["id"], frame(T)))
        cols, s_ = 4, 0.25
        rows = (len(tiles) + cols - 1) // cols
        out = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * s_ * cols), int(H * s_ * rows))
        cr = cairo.Context(out)
        for i, (sid, im) in enumerate(tiles):
            cr.save(); cr.translate((i % cols) * W * s_, (i // cols) * H * s_); cr.scale(s_, s_)
            cr.set_source_surface(im, 0, 0); cr.paint(); cr.restore()
        out.write_to_png(os.path.join(B, "sheet.png"))
        print(os.path.join(B, "sheet.png"))
    elif sys.argv[1] == "video":
        write_srt()
        os.makedirs(os.path.join(B, "seg"), exist_ok=True)
        N = int(round(TL["total"] * FPS))
        step = 240
        tasks = [(i, f, min(N, f + step)) for i, f in enumerate(range(0, N, step))]
        with Pool(int(os.environ.get("JOBS", "4"))) as pool:
            segs = []
            for k, s in enumerate(pool.imap(render_chunk, tasks)):
                segs.append(s)
                print(f"{k + 1}/{len(tasks)}", flush=True)
        with open(os.path.join(B, "seg", "list.txt"), "w") as f:
            for s in segs:
                f.write(f"file '{os.path.basename(s)}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(B, "seg", "list.txt"),
                        "-c", "copy", os.path.join(B, "frames.mp4")], check=True)
        print("done", N, "frames")
