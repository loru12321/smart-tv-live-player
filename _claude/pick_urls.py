# -*- coding: utf-8 -*-
from pathlib import Path

text = Path(r"C:\Users\loru\AppData\Local\Temp\ipv4.m3u").read_text(encoding="utf-8").splitlines()
want = ("TVBS", "翡翠", "明珠", "凤凰", "鳳凰", "无线", "無線", "Viu", "HOY", "港台", "澳视", "澳視", "东森", "東森", "三立", "八大", "纬来", "緯來", "中天", "中视", "台视", "华视", "民视", "HBO", "Cinemax", "AXN", "Discovery", "Animax", "Hakka", "客家")
name = None
rows = []
for line in text:
    if line.startswith("#EXTINF") and "港澳" in line:
        name = line.split(",", 1)[-1].strip()
    elif line.startswith("http") and name:
        if any(w.lower() in name.lower() for w in want):
            rows.append(name + "\t" + line.strip())
        name = None
    elif line.startswith("#"):
        pass
    else:
        name = None
extra = [
    "无线新闻\thttps://h5cdn3.kylintv.tv/live/tvbnews_iphone.m3u8",
    "HOY TV\thttps://liveopen.siliconweb.com/openTvLive/liveopen/playlist.m3u8",
    "有线开电视\thttp://uc6.i-cable.com/live_freedirect/opentvhd001_h.live/playlist.m3u8",
    "台视新闻\thttps://live.wcetv.com/hls/master-ttvnews.m3u8",
    "TVBS亚洲\thttp://38.64.72.148/hls/modn/list/4005/playlist.m3u8",
    "客家电视\thttps://h5cul1yar48um3t.wcetv.com/hls/hakkatv.m3u8",
    "德国之声\thttps://dwamdstream102.akamaized.net/hls/live/2015525/dwstream102/index.m3u8",
    "阿里郎\thttps://amdlive-ch01-ctnd-com.akamaized.net/arirang_1ch/smil:arirang_1ch.smil/playlist.m3u8",
]
Path(r"C:\Users\loru\AppData\Local\Temp\tv-test-urls.txt").write_text("\n".join(rows + extra) + "\n", encoding="utf-8")
print(len(rows), "from list")
