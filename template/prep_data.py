"""Illustrative ticket response times in minutes. Replace with your own source."""
from pathlib import Path
import json
import statistics

minutes = [2, 3, 4, 5, 46]
data = dict(minutes=minutes, mean=statistics.mean(minutes), median=statistics.median(minutes))
build = Path(__file__).parent / "build"
build.mkdir(exist_ok=True)
(build / "data.json").write_text(json.dumps(data, indent=2))
