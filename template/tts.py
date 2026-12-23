"""Make narration audio with Kokoro (af_heart). Writes video/build/voice.wav and timeline.json.

A line in narration.py is one of:
  "text"                                  plain line, default speed and pause
  ("speech", "subtitle")                  speech differs from the subtitle (numbers, symbols)
  dict(parts=[("phrase", speed), ...],    a DIRECTED line: speed per phrase, then
       sub="subtitle", pause=0.55)        the silence after the line (both optional except parts)
A line ending in ' ||' gets a long pause (plain and tuple lines). Inside a directed line, a phrase ending
in '...' gets a 0.5 s beat after it; ',' or ':' 0.12 s; otherwise 0.22 s.
"""
import sys, os, json, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from narration import SCENES
import misaki.espeak
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_data_path(os.path.join(os.path.dirname(__import__('espeakng_loader').__file__), 'espeak-ng-data'))
from kokoro import KPipeline
SR = 24000; SPEED = float(os.environ.get("SPEED", "0.86")); VOICE = os.environ.get("VOICE", "af_heart")
out = os.path.join(os.path.dirname(__file__), "build"); os.makedirs(out, exist_ok=True)
p = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
LEAD, GAP, LONG, TAIL = 0.6, 0.36, 1.1, 0.45
audio = []; t = 0.0; tl = []


def add(sec):
    global t; audio.append(np.zeros(int(sec * SR), np.float32)); t += sec


def say(text, speed):
    a = np.concatenate([np.asarray(x, np.float32) for _, _, x in p(text, voice=VOICE, speed=speed)])
    nz = np.where(np.abs(a) > 0.01)[0]  # trim near-silence at both ends
    return a[max(0, nz[0] - 600): nz[-1] + 1200]


def beat(phrase):
    return 0.5 if phrase.endswith("...") else 0.12 if phrase.endswith((",", ":")) else 0.22


for sid, lines in SCENES:
    s0 = t; add(LEAD); cues = []
    for ln in lines:
        if isinstance(ln, dict):  # directed line
            parts = ln["parts"]
            speech = " ".join(ph for ph, _ in parts)
            sub = ln.get("sub", speech)
            pieces = []
            for j, (ph, spd) in enumerate(parts):
                pieces.append(say(ph, spd * SPEED / 0.86))
                if j < len(parts) - 1:
                    pieces.append(np.zeros(int(beat(ph) * SR), np.float32))
            a = np.concatenate(pieces)
            pause = ln.get("pause", GAP)
        else:
            speech, sub = (ln if isinstance(ln, tuple) else (ln, ln))
            long = speech.endswith("||"); speech = speech.replace("||", "").strip(); sub = sub.replace("||", "").strip()
            a = say(speech, SPEED * (0.88 if len(speech.split()) <= 9 else 1.0))
            pause = LONG if long else GAP
        cues.append(dict(start=round(t - s0, 3), gstart=round(t, 3), dur=round(len(a) / SR, 3), text=sub))
        audio.append(a); t += len(a) / SR
        add(pause)
    add(TAIL)
    tl.append(dict(id=sid, start=round(s0, 3), dur=round(t - s0, 3), cues=cues))
    print(sid, round(t - s0, 1), flush=True)
v = np.concatenate(audio); sf.write(os.path.join(out, "voice.wav"), v, SR)
json.dump(dict(total=round(t, 3), scenes=tl), open(os.path.join(out, "timeline.json"), "w"), indent=1)
print("TOTAL", round(t, 1), "s")
