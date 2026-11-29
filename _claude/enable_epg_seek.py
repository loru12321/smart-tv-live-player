# -*- coding: utf-8 -*-
import json
from pathlib import Path

TMP = Path.home() / "AppData/Local/Temp"
cfg = json.loads((TMP / "mytv-live.json").read_text(encoding="utf-8"))
print("follow", cfg["epgSourceFollowIptv"], "timeline", cfg["videoPlayerEpgTimeline"], "mode", cfg["videoPlayerSeekToMode"])
print("keys", cfg["keyDownEventLeft"], cfg["keyDownEventRight"])
print("render", cfg["videoPlayerRenderMode"], "timeout", cfg["videoPlayerLoadTimeout"])
print("sources", [s["name"] for s in cfg["iptvSourceList"]["value"]])
cfg["epgSourceFollowIptv"] = True
cfg["videoPlayerEpgTimeline"] = True
cfg["keyDownEventLeft"] = "SeekBackward"
cfg["keyDownEventRight"] = "SeekForward"
cfg["keyDownEventLongLeft"] = "SeekBackward"
cfg["keyDownEventLongRight"] = "SeekForward"
cfg["videoPlayerSeekToMode"] = "RELOAD_URL"
cfg["iptvPLTVToTVOD"] = True
body = json.dumps(cfg, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
head = (
    "POST /api/configs HTTP/1.0\r\n"
    "Host: localhost\r\n"
    "Content-Type: application/json; charset=utf-8\r\n"
    "Content-Length: %d\r\n"
    "Connection: close\r\n\r\n" % len(body)
).encode("ascii")
(TMP / "mytv-post.bin").write_bytes(head + body)
print("bytes", len(body))
