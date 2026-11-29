# -*- coding: utf-8 -*-
import json
from pathlib import Path

TMP = Path.home() / "AppData/Local/Temp"
cfg = json.loads((TMP / "mytv-live.json").read_text(encoding="utf-8"))
print("left", cfg.get("keyDownEventLeft"), "mode", cfg.get("videoPlayerSeekToMode"))
print("last", cfg["iptvChannelLastPlay"]["name"], cfg["iptvChannelLastPlay"]["lineList"]["value"][0]["url"][:120])
cfg["keyDownEventLeft"] = "SeekBackward"
cfg["keyDownEventRight"] = "SeekForward"
cfg["keyDownEventLongLeft"] = "SeekBackward"
cfg["keyDownEventLongRight"] = "SeekForward"
cfg["videoPlayerSeekToMode"] = "SEEK_TO"
body = json.dumps(cfg, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
head = (
    "POST /api/configs HTTP/1.0\r\nHost: localhost\r\n"
    "Content-Type: application/json; charset=utf-8\r\n"
    "Content-Length: %d\r\nConnection: close\r\n\r\n" % len(body)
).encode("ascii")
(TMP / "mytv-post.bin").write_bytes(head + body)
