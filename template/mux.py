"""Make a soft synth pad, mix it under the voice, and mux with the rendered frames."""
import os, sys, json, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from narration import OUT_NAME
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "build")
v, sr = sf.read(os.path.join(B, "voice.wav"), dtype="float32")
n = len(v); T = np.arange(n) / sr
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
# Cmaj7 - Am7 - Fmaj7 - G6, 8 s each, soft and low
chords = [[48, 55, 59, 64], [45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 55, 59]]
CH = 8.0
pad = np.zeros(n, np.float32)
rng = np.random.default_rng(1)
k = 0
while k * CH < n / sr + CH:
    t0 = k * CH; ch = chords[k % 4]
    a, b = int(max(0, (t0 - 1.5)) * sr), int(min(n / sr, t0 + CH + 2.5) * sr)
    if a >= n: break
    tt = T[a:b] - t0
    env = np.clip((tt + 1.5) / 3.0, 0, 1) * np.clip((CH + 2.5 - tt) / 3.0, 0, 1)
    env = env * env * (3 - 2 * env)
    for m in ch + [ch[0] - 12]:
        f = hz(m)
        for det, amp in ((-0.12, 0.5), (0.12, 0.5), (0.0, 0.25)):
            ph = rng.random() * 6.28
            w = np.sin(2 * np.pi * (f + det) * tt + ph) + 0.18 * np.sin(2 * np.pi * 2 * (f + det) * tt + ph)
            pad[a:b] += (amp * env * w).astype(np.float32) * (0.6 if m < 48 else 0.35)
    k += 1
# slow tremolo-free swell, gentle lowpass by moving average
kern = np.ones(9) / 9
pad = np.convolve(pad, kern, mode="same").astype(np.float32)
pad /= np.abs(pad).max() + 1e-9
# duck under narration
env_v = np.convolve(np.abs(v), np.ones(int(0.3 * sr)) / int(0.3 * sr), mode="same")
duck = 1 - 0.45 * np.clip(env_v / (env_v.max() * 0.15), 0, 1)
fade = np.clip(T / 3, 0, 1) * np.clip((n / sr - T) / 4, 0, 1)
music = pad * duck * fade * 0.075
vn = v / (np.abs(v).max() + 1e-9) * 0.85
mix = vn + music * float(os.environ.get("MUSIC", "1"))
mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write(os.path.join(B, "mix.wav"), mix, sr)
out = os.path.join(HERE, OUT_NAME + ".mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(B, "frames.mp4"), "-i", os.path.join(B, "mix.wav"),
                "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
print(out)
