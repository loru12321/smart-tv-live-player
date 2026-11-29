# -*- coding: utf-8 -*-
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin

for key in list(os.environ):
    if "proxy" in key.lower():
        os.environ.pop(key, None)
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def get(url, limit=12000, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "Mytv.Android"})
    with OPENER.open(req, timeout=timeout) as resp:
        return resp.status, resp.read(limit)


def playable(url):
    try:
        status, data = get(url)
    except Exception as e:
        return False, type(e).__name__
    if data[:1] == b"\x47":
        return True, "ts"
    text = data.decode("utf-8", "replace")
    nxt = None
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            nxt = urljoin(url, line)
            break
    if not nxt:
        return False, "empty"
    try:
        status2, data2 = get(nxt)
    except Exception as e:
        return False, "child " + type(e).__name__
    if data2[:1] == b"\x47" or b"#EXT" in data2[:30]:
        if data2[:1] != b"\x47" and b"#EXT" in data2[:20]:
            seg = None
            for line in data2.decode("utf-8", "replace").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    seg = urljoin(nxt, line)
                    break
            if not seg:
                return False, "no seg"
            try:
                status3, data3 = get(seg, limit=1500)
                return (data3[:1] == b"\x47" or len(data3) > 200), "seg"
            except Exception as e:
                return False, "seg " + type(e).__name__
        return True, "media"
    return False, "nomedia"


def main():
    text = Path(r"C:\Users\loru\AppData\Local\Temp\ipv4.m3u").read_text(encoding="utf-8")
    items = []
    name = None
    group = ""
    for line in text.splitlines():
        if line.startswith("#EXTINF"):
            group = ""
            if 'group-title="' in line:
                group = line.split('group-title="', 1)[1].split('"', 1)[0]
            name = line.split(",", 1)[-1].strip()
        elif line.startswith("http") and name:
            items.append((group, name, line.strip()))
            name = None
    extra = [
        ("probe", "TVBS-Asia", "http://38.64.72.148/hls/modn/list/4005/playlist.m3u8"),
        ("probe", "TVBS-alt", "http://198.16.100.186:8278/tvbs_n/playlist.m3u8?tid=MA4A2233260122332601&ct=19249&tsum=513a9dcb42fa8b98e1792d513dd3e2ee"),
    ]
    todo = items + extra
    print("count", len(todo))
    ok = []
    with ThreadPoolExecutor(12) as pool:
        futs = {pool.submit(playable, url): (group, name, url) for group, name, url in todo}
        for fut in as_completed(futs):
            group, name, url = futs[fut]
            good, why = fut.result()
            mark = "OK" if good else "NO"
            if good or "TVBS" in name.upper():
                print(f"{mark} {why} [{group}] {name} {url[:110]}")
            if good:
                ok.append((group, name, url))
    out = Path(r"C:\Users\loru\AppData\Local\Temp\ipv4-ok.txt")
    out.write_text("\n".join(f"{g}\t{n}\t{u}" for g, n, u in ok), encoding="utf-8")
    print("playable", len(ok))


if __name__ == "__main__":
    main()
