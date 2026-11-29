# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

html = Path(r"C:\Users\loru\AppData\Local\Temp\panel.html").read_text(encoding="utf-8")
data = json.loads(re.search(r'id="ng-state"[^>]*>(.*?)</script>', html).group(1))
settings = data["3312369899"]["b"]["SETTINGS"]
for k, v in settings.items():
    blob = k + json.dumps(v, ensure_ascii=False)
    if any(s in blob.lower() for s in ("seek", "replay", "playback", "time", "shift", "control")):
        print(k, json.dumps(v, ensure_ascii=False)[:300])
