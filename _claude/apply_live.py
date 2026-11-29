# -*- coding: utf-8 -*-
"""Push the black-screen fix and the direct-play playlist to 电视直播."""
import json
import urllib.error
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:10591/"
ROOT = Path(r"C:\Users\loru\Desktop\电视")
PLAYLIST = (ROOT / "直播可直连.m3u").read_text(encoding="utf-8")
FILES = "/data/user/0/com.github.mytv.android/files"
NAME = "iptv_direct_live.m3u"


def call(method, path, payload=None, timeout=20):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read()
        return resp.status, body


def main():
    try:
        status, body = call("GET", "api/configs", timeout=6)
    except Exception as e:
        print("TV_OFFLINE", e)
        return 2
    cfg = json.loads(body.decode("utf-8"))
    print("render_before", cfg.get("videoPlayerRenderMode"))
    print("stop_previous", cfg.get("videoPlayerStopPreviousMediaItem"))
    cfg["videoPlayerRenderMode"] = "TEXTURE_VIEW"
    cfg["videoPlayerStopPreviousMediaItem"] = False

    status, body = call(
        "POST",
        "api/file/content-with-dir",
        {"dir": FILES, "filename": NAME, "content": PLAYLIST},
        timeout=30,
    )
    print("file", status, body[:200])

    sources = cfg["iptvSourceList"]["value"]
    url = FILES + "/" + NAME
    entry = {
        "name": "直播可直连",
        "url": url,
        "sourceType": 1,
        "aggregateSources": [],
        "mac": None,
        "userName": None,
        "password": None,
        "format": None,
        "transformJs": None,
        "protocol": None,
        "port": None,
        "httpUserAgent": "",
        "httpProxy": None,
        "epg": None,
        "disableChannelPreview": False,
        "disableDelayDetection": False,
        "autoRefresh": 0,
    }
    sources = [s for s in sources if s.get("name") != "直播可直连" and "WebView" not in s.get("name", "")]
    sources.append(entry)
    cfg["iptvSourceList"] = {"value": sources}
    cfg["iptvSourceCurrentIdx"] = len(sources) - 1
    status, body = call("POST", "api/configs", cfg, timeout=30)
    print("config", status, body[:200])
    print("sources", [s.get("name") for s in sources])
    print("render_after", cfg["videoPlayerRenderMode"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
