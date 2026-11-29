# -*- coding: utf-8 -*-
import json
from pathlib import Path

d = json.loads(Path(r"C:\Users\loru\AppData\Local\Temp\mytv-live.json").read_text(encoding="utf-8"))
needles = ("seek", "key", "play", "pltv", "tvod", "catch", "control", "remote", "dpad", "rewind", "forward", "progress", "timeShift", "timeshift")
for k, v in d.items():
    blob = (k + json.dumps(v, ensure_ascii=False)).lower()
    if any(n.lower() in blob for n in needles):
        s = json.dumps(v, ensure_ascii=False)
        if len(s) > 220:
            s = s[:220]
        print(k, s)
