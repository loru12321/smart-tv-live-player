# -*- coding: utf-8 -*-
"""Probe live streams from the home WLAN, bypassing the Clash TUN."""
import json
import re
import socket
import ssl
import urllib.request
from collections import Counter
from pathlib import Path

import os
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(r"C:\Users\loru\Desktop\电视")
OUT = ROOT / "_claude" / "probe_ok.json"
# Direct connection. Do not inherit a local proxy, so a hit means the
# stream answers on the normal network path.
for key in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
    os.environ.pop(key, None)
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def fetch(url, timeout=8, limit=8000):
    req = urllib.request.Request(url, headers={"User-Agent": "Mytv.Android"})
    with OPENER.open(req, timeout=timeout) as resp:
        data = resp.read(limit)
        return resp.status, resp.headers.get("Content-Type", ""), data

def looks_live(data: bytes) -> bool:
    text = data.decode("utf-8", "replace").lower()
    if "#extm3u" in text or "#extinf" in text or ".ts" in text or ".m4s" in text or "mpegurl" in text:
        return True
    # MPEG-TS sync byte
    return data[:1] == b"\x47"

CANDIDATES = [
    ("香港", "凤凰卫视中文", "https://live.ifeng.com/live/100"),  # page, skip if not m3u
    ("香港", "凤凰卫视资讯", "https://play.fengshows.com/live/PHOENIX_INFO.m3u8"),
    ("香港", "凤凰卫视中文", "https://play.fengshows.com/live/PHOENIX_CHINESE.m3u8"),
    ("香港", "凤凰卫视香港", "https://play.fengshows.com/live/PHOENIX_HK.m3u8"),
    ("香港", "港台电视31", "https://rthk.hk/feeds/dtt/rthktv31_https.m3u8"),
    ("香港", "港台电视32", "https://rthk.hk/feeds/dtt/rthktv32_https.m3u8"),
    ("香港", "港台电视31", "https://rthktv31-live.akamaized.net/hls/live/2036818/RTHKTV31/master.m3u8"),
    ("香港", "港台电视32", "https://rthktv32-live.akamaized.net/hls/live/2036819/RTHKTV32/master.m3u8"),
    ("香港", "HOY TV", "https://liveopen.siliconweb.com/openTvLive/liveopen/playlist.m3u8"),
    ("香港", "有线开电视", "http://uc6.i-cable.com/live_freedirect/opentvhd001_h.live/playlist.m3u8"),
    ("香港", "无线新闻", "https://h5cdn3.kylintv.tv/live/tvbnews_iphone.m3u8"),
    ("澳门", "澳视澳门", "https://live3.tdm.com.mo/ch1/_definst_/ch1.live/playlist.m3u8"),
    ("澳门", "澳视澳门", "https://live3.tdm.com.mo/ch1/ch1.live/playlist.m3u8"),
    ("澳门", "澳视葡文", "https://live3.tdm.com.mo/ch2/ch2.live/playlist.m3u8"),
    ("澳门", "澳视资讯", "https://live3.tdm.com.mo/ch3/ch3.live/playlist.m3u8"),
    ("台湾", "华视", "https://live.cts.com.tw/hls/live/stream.m3u8"),
    ("台湾", "民视新闻", "https://live.ftv.com.tw/hls/live/stream.m3u8"),
    ("国际", "France 24", "https://static.france24.com/live/F24_EN_HI_HLS/live_web.m3u8"),
    ("国际", "DW", "https://dwamdstream102.akamaized.net/hls/live/2015525/dwstream102/index.m3u8"),
    ("国际", "NHK World", "https://nhkwlive-ojp.akamaized.net/hls/live/2003459/nhkwlive-ojp-en/index.m3u8"),
    ("国际", "Al Jazeera", "https://live-hls-web-aje.getaj.net/AJE/01.m3u8"),
    ("国际", "CNA", "https://d2e1asnsl7br7b.cloudfront.net/7784e205e72f43aeb4a48ec97f66ebbe/index.m3u8"),
    ("国际", "Arirang", "https://amdlive-ch01-ctnd-com.akamaized.net/arirang_1ch/smil:arirang_1ch.smil/playlist.m3u8"),
    ("国际", "NASA TV", "https://ntv1.akamaized.net/hls/live/2014075/NASA-NTV1-HLS/master.m3u8"),
]

LISTS = {
    "香港": "https://iptv-org.github.io/iptv/countries/hk.m3u",
    "澳门": "https://iptv-org.github.io/iptv/countries/mo.m3u",
    "台湾": "https://iptv-org.github.io/iptv/countries/tw.m3u",
}

def parse_m3u(text, group):
    items = []
    name = None
    for line in text.splitlines():
        if line.startswith("#EXTINF"):
            m = re.search(r",(.+)$", line)
            name = (m.group(1).strip() if m else group)
            if "geo-blocked" in line.lower() or "[Not 24/7]" in line:
                name = None
        elif line.startswith("http") and name:
            items.append((group, name, line.strip()))
            name = None
    return items

def check(item):
    group, name, url = item
    try:
        status, ctype, data = fetch(url, timeout=7)
        if looks_live(data):
            return {"group": group, "name": name, "url": url, "status": status, "type": ctype[:60]}
        return None
    except Exception:
        return None

def main():
    items = list(CANDIDATES)
    for group, url in LISTS.items():
        try:
            status, ctype, data = fetch(url, timeout=20, limit=2_000_000)
            text = data.decode("utf-8", "replace")
            parsed = parse_m3u(text, group)
            print(f"LIST {group} {status} channels {len(parsed)}")
            items.extend(parsed)
        except Exception as e:
            print(f"LIST FAIL {group} {e}")

    # One URL per channel name, prefer https
    picked = {}
    for group, name, url in items:
        key = (group, name.split("(")[0].strip())
        prev = picked.get(key)
        if prev is None or (url.startswith("https") and not prev[2].startswith("https")):
            picked[key] = (group, name, url)
    todo = list(picked.values())
    print("probing", len(todo))
    ok = []
    with ThreadPoolExecutor(16) as pool:
        futures = [pool.submit(check, item) for item in todo]
        for fut in as_completed(futures):
            hit = fut.result()
            if hit:
                ok.append(hit)
                print(f"OK {hit['status']} {hit['group']} {hit['name']}")
    ok.sort(key=lambda x: (x["group"], x["name"]))
    OUT.write_text(json.dumps(ok, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", len(ok))

if __name__ == "__main__":
    main()
