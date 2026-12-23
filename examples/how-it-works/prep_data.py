"""Use exactly the same fictional ticket waits as the introductory demo."""
import json
from pathlib import Path
from statistics import mean, median

waits = [2, 3, 4, 5, 46]
data = dict(waits=waits, average=mean(waits), middle=median(waits))
build = Path(__file__).parent / "build"
build.mkdir(exist_ok=True)
(build / "data.json").write_text(json.dumps(data, indent=2))
