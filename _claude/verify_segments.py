# -*- coding: utf-8 -*-
"""Confirm a playlist yields a media segment, not only a 200 playlist."""
import json
import os
import re
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

for key in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
    os.environ.pop(key, None)
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def get(url, limit=20000, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "Mytv.Android"})
    with OPENER.open(req, timeout=timeout) as resp:
        return resp.status, resp.read(limit)

def first_uri(text, base):
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        return urljoin(base, line)
    return None

items = json.loads(Path(r"C:\Users\loru\Desktop\电视\_claude\probe_ok.json").read_text(encoding="utf-8"))
kept = []
for item in items:
    url = item["url"]
    try:
        status, data = get(url)
    except Exception as e:
        print(f"FAIL open {item['name']} {e}")
        continue
    if data[:1] == b"\x47":
        print(f"TS  {item['name']}")
        kept.append(item)
        continue
    text = data.decode("utf-8", "replace")
    nxt = first_uri(text, url)
    if not nxt:
        print(f"EMPTY {item['name']}")
        continue
    try:
        status2, data2 = get(nxt)
    except Exception as e:
        print(f"FAIL child {item['name']} {e}")
        continue
    if data2[:1] == b"\x47" or b".ts" in data2[:500] or b".m4s" in data2[:800] or b"#EXTINF" in data2[:800]:
        # one more hop if still a playlist
        if data2[:1] != b"\x47" and b"#EXT" in data2[:20]:
            seg = first_uri(data2.decode("utf-8", "replace"), nxt)
            try:
                status3, data3 = get(seg, limit=2000)
                ok = data3[:1] == b"\x47" or len(data3) > 200
                print(f"{'SEG' if ok else 'BAD'} {status3} {len(data3)} {item['name']}")
                if ok:
                    kept.append(item)
            except Exception as e:
                print(f"FAIL seg {item['name']} {e}")
        else:
            print(f"MEDIA {item['name']}")
            kept.append(item)
    else:
        print(f"NOMEDIA {status2} {data2[:40]!r} {item['name']}")

Path(r"C:\Users\loru\Desktop\电视\_claude\probe_playable.json").write_text(
    json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("playable", len(kept))
