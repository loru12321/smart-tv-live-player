# -*- coding: utf-8 -*-
"""Talk to the MyTV panel through adb, because it listens on IPv6 only."""
import json
import subprocess
from pathlib import Path

ADB = str(Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe")
TV = "192.168.1.10:5555"
ROOT = Path(r"C:\Users\loru\Desktop\电视")
TMP = Path.home() / "AppData/Local/Temp"
FILES = "/data/user/0/com.github.mytv.android/files"
NAME = "iptv_direct_live.m3u"


def adb(*args, input_bytes=None, timeout=60):
    return subprocess.run(
        [ADB, "-s", TV, *args],
        input=input_bytes,
        capture_output=True,
        timeout=timeout,
    )


def panel(method, path, payload=None, timeout=40):
    body = b""
    headers = [f"{method} {path} HTTP/1.0", "Host: localhost", "Connection: close"]
    if payload is not None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers.append("Content-Type: application/json; charset=utf-8")
        headers.append(f"Content-Length: {len(body)}")
    raw = ("\r\n".join(headers) + "\r\n\r\n").encode("ascii") + body
    local = TMP / "mytv-http-req.bin"
    local.write_bytes(raw)
    push = adb("push", str(local), "/data/local/tmp/mytv-http-req.bin")
    if push.returncode != 0:
        raise RuntimeError(push.stderr.decode("utf-8", "replace"))
    run = adb(
        "shell",
        "toybox nc -w 12 ::1 10591 < /data/local/tmp/mytv-http-req.bin > /data/local/tmp/mytv-http-resp.bin",
        timeout=timeout,
    )
    if run.returncode != 0:
        raise RuntimeError(run.stderr.decode("utf-8", "replace") or run.stdout)
    local_resp = TMP / "mytv-http-resp.bin"
    pull = adb("pull", "/data/local/tmp/mytv-http-resp.bin", str(local_resp), timeout=timeout)
    if pull.returncode != 0:
        raise RuntimeError(pull.stderr.decode("utf-8", "replace"))
    data = local_resp.read_bytes()
    if b"\r\n\r\n" not in data:
        raise RuntimeError(data[:300])
    head, resp = data.split(b"\r\n\r\n", 1)
    status = head.split(b"\r\n", 1)[0].decode("ascii", "replace")
    return status, resp


def main():
    status, body = panel("GET", "/api/configs", timeout=30)
    print("GET", status, "bytes", len(body))
    cfg = json.loads(body.decode("utf-8"))
    print("render_before", cfg.get("videoPlayerRenderMode"))
    cfg["videoPlayerRenderMode"] = "TEXTURE_VIEW"
    cfg["videoPlayerStopPreviousMediaItem"] = False

    playlist = (ROOT / "直播可直连.m3u").read_text(encoding="utf-8")
    status, body = panel(
        "POST",
        "/api/file/content-with-dir",
        {"dir": FILES, "filename": NAME, "content": playlist},
        timeout=40,
    )
    print("file", status, body[:180])

    sources = cfg["iptvSourceList"]["value"]
    sources = [
        s
        for s in sources
        if "WebView" not in str(s.get("name", "")) and s.get("name") != "直播可直连"
    ]
    sources.append(
        {
            "name": "直播可直连",
            "url": FILES + "/" + NAME,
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
    )
    cfg["iptvSourceList"] = {"value": sources}
    cfg["iptvSourceCurrentIdx"] = len(sources) - 1
    status, body = panel("POST", "/api/configs", cfg, timeout=40)
    print("config", status, body[:180])
    print("sources", [s.get("name") for s in sources])
    print("idx", cfg["iptvSourceCurrentIdx"])


if __name__ == "__main__":
    main()
