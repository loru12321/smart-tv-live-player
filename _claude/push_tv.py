# -*- coding: utf-8 -*-
"""Apply the channel-switch fix and the direct playlist on 192.168.1.10."""
import json
import subprocess
from pathlib import Path

ADB = str(Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe")
TV = "192.168.1.10:5555"
ROOT = Path(r"C:\Users\loru\Desktop\电视")
TMP = Path.home() / "AppData/Local/Temp"
FILES = "/data/user/0/com.github.mytv.android/files"
PLAYLIST_NAME = "iptv_direct_live.m3u"
DROP = (
    "③港澳台+台湾测速源（Guovin）",
    "⑤台湾台官方源（iptv-org）",
    "⑥外国台·法国时尚（Paris优先）",
    "⑦外国台·韩国卫视（SBS/MBC/EBS）",
    "⑧外国台·国际新闻（高清）",
)


def adb(*args, timeout=60):
    result = subprocess.run(
        [ADB, "-s", TV, *args],
        capture_output=True,
        timeout=timeout,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace") or result.stdout)
    return result


def panel(method, path, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    head = (
        f"{method} {path} HTTP/1.0\r\n"
        "Host: localhost\r\n"
        "Content-Type: application/json; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n\r\n"
    ).encode("ascii")
    req = TMP / "mytv-post.bin"
    req.write_bytes(head + body)
    adb("push", str(req), "/data/local/tmp/mytv-post.bin")
    adb(
        "shell",
        "/system/bin/busybox nc -w 20 127.0.0.1 10591 "
        "< /data/local/tmp/mytv-post.bin > /data/local/tmp/mytv-post-resp.bin",
        timeout=40,
    )
    adb("pull", "/data/local/tmp/mytv-post-resp.bin", str(TMP / "mytv-post-resp.bin"))
    data = (TMP / "mytv-post-resp.bin").read_bytes()
    status = data.split(b"\r\n", 1)[0].decode("ascii", "replace")
    resp = data.split(b"\r\n\r\n", 1)[-1]
    return status, resp


def main():
    cfg = json.loads((TMP / "mytv-cfg.json").read_text(encoding="utf-8"))
    cfg["videoPlayerRenderMode"] = "TEXTURE_VIEW"
    cfg["videoPlayerStopPreviousMediaItem"] = False

    playlist = (ROOT / "港澳台国际可直连.m3u").read_text(encoding="utf-8")
    status, resp = panel(
        "POST",
        "/api/file/content-with-dir",
        {"dir": FILES, "filename": PLAYLIST_NAME, "content": playlist},
    )
    print("file", status, resp[:160])

    direct = {
        "name": "港澳台·国际可直连",
        "url": FILES + "/" + PLAYLIST_NAME,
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
        "disableChannelPreview": True,
        "disableDelayDetection": False,
        "autoRefresh": 0,
    }
    sources = [
        s
        for s in cfg["iptvSourceList"]["value"]
        if s.get("name") not in DROP and s.get("name") != direct["name"]
    ]
    for source in sources:
        if source.get("sourceType") == 4:
            kept = [
                item
                for item in source.get("aggregateSources") or []
                if item.get("name") not in DROP and item.get("name") != "港澳台·国际可直连"
            ]
            kept.insert(
                2,
                {"name": "港澳台·国际可直连", "url": direct["url"]},
            )
            source["aggregateSources"] = kept
    sources.insert(1, direct)
    cfg["iptvSourceList"] = {"value": sources}
    cfg["iptvSourceCurrentIdx"] = 0

    status, resp = panel("POST", "/api/configs", cfg)
    print("config", status, resp[:200])
    print("sources:")
    for source in sources:
        print(" -", source.get("name"))
        for item in source.get("aggregateSources") or []:
            print("    ", item.get("name"))


if __name__ == "__main__":
    main()
