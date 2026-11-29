# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

html = Path(r"C:\Users\loru\AppData\Local\Temp\panel.html").read_text(encoding="utf-8")
match = re.search(r'id="ng-state"[^>]*>(.*?)</script>', html)
data = json.loads(match.group(1))
blob = json.dumps(data, ensure_ascii=False)
for key in ["KEY_LEFT", "SeekForward", "NoAction", "RELOAD", "快进", "回退", "回放", "SEEK"]:
    print(key, blob.find(key))

# Walk translations
def walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("CONTROL", "PLAYER", "KEY") or "KEY" in str(k) or "SEEK" in str(k) or "PLAY" in str(k):
                if isinstance(v, dict) and len(json.dumps(v)) < 8000:
                    print("\n##", path + "/" + str(k))
                    print(json.dumps(v, ensure_ascii=False, indent=1)[:4000])
            walk(v, path + "/" + str(k))
    elif isinstance(node, list) and node and isinstance(node[0], dict):
        for i, item in enumerate(node[:3]):
            walk(item, path + f"[{i}]")

walk(data)
