# -*- coding: utf-8 -*-
import json
from pathlib import Path

TMP = Path.home() / "AppData/Local/Temp"
cfg = json.loads((TMP / "mytv-live.json").read_text(encoding="utf-8"))
url = (
    "http://ucdn.sd.chinamobile.com:8089/00/SNM/CHANNEL00000304/index.m3u8"
    "?startTime=1795926600&endTime=1795927800"
)
last = cfg["iptvChannelLastPlay"]
last["name"] = "江苏卫视"
last["standardName"] = "江苏卫视"
last["epgName"] = "江苏卫视"
last["channelNumber"] = 34
line = last["lineList"]["value"][0]
line["url"] = url
line["httpUserAgent"] = "Mytv.Android"
cfg["keyDownEventLeft"] = "SeekBackward"
cfg["keyDownEventRight"] = "SeekForward"
cfg["keyDownEventLongLeft"] = "SeekBackward"
cfg["keyDownEventLongRight"] = "SeekForward"
cfg["videoPlayerSeekToMode"] = "RELOAD_URL"
body = json.dumps(cfg, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
head = (
    "POST /api/configs HTTP/1.0\r\nHost: localhost\r\n"
    "Content-Type: application/json; charset=utf-8\r\n"
    "Content-Length: %d\r\nConnection: close\r\n\r\n" % len(body)
).encode("ascii")
(TMP / "mytv-post.bin").write_bytes(head + body)
print("posted-ready", url)
