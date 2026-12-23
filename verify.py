"""Check an MP4 and matching SRT. Usage: python verify.py examples/waiting-time.mp4"""
import json
from pathlib import Path
import re
import subprocess
import sys

movie = Path(sys.argv[1])
media = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", movie
]))
streams = {s["codec_type"]: s for s in media["streams"]}
video, audio = streams["video"], streams["audio"]
assert (video["width"], video["height"], video["codec_name"]) == (1920, 1080, "h264")
assert audio["codec_name"] == "aac"
assert abs(float(audio["duration"]) - float(video["duration"])) < 0.2
duration = float(media["format"]["duration"])


def seconds(stamp):
    h, m, s, ms = map(int, re.split("[:,]", stamp))
    return h * 3600 + m * 60 + s + ms / 1000


end = 0
blocks = movie.with_suffix(".srt").read_text().strip().split("\n\n")
for i, block in enumerate(blocks, 1):
    number, times, text = block.split("\n", 2)
    start, stop = map(seconds, times.split(" --> "))
    assert int(number) == i and text.strip()
    assert end <= start < stop <= duration + 0.05, times
    end = stop
subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", movie, "-f", "null", "-"], check=True)
print(f"Passed: {duration:.1f}s, 1080p H.264, AAC, {len(blocks)} captions")
