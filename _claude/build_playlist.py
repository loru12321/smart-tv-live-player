# -*- coding: utf-8 -*-
from pathlib import Path

root = Path(r"C:\Users\loru\Desktop\电视")
base = (root / "中国直播_央视卫视地方.m3u").read_text(encoding="utf-8")
extra = """#EXTINF:-1 tvg-name="无线新闻" group-title="06 香港",无线新闻
https://h5cdn3.kylintv.tv/live/tvbnews_iphone.m3u8
#EXTINF:-1 tvg-name="HOY TV" group-title="06 香港",HOY TV
https://liveopen.siliconweb.com/openTvLive/liveopen/playlist.m3u8
#EXTINF:-1 tvg-name="有线开电视" group-title="06 香港",有线开电视
http://uc6.i-cable.com/live_freedirect/opentvhd001_h.live/playlist.m3u8
#EXTINF:-1 tvg-name="台视新闻" group-title="07 台湾",台视新闻
https://live.wcetv.com/hls/master-ttvnews.m3u8
#EXTINF:-1 tvg-name="TVBS亚洲" group-title="07 台湾",TVBS亚洲
http://38.64.72.148/hls/modn/list/4005/playlist.m3u8
#EXTINF:-1 tvg-name="客家电视" group-title="07 台湾",客家电视
https://h5cul1yar48um3t.wcetv.com/hls/hakkatv.m3u8
#EXTINF:-1 tvg-name="原住民族电视台" group-title="07 台湾",原住民族电视台
https://streamipcfapp.akamaized.net/live/_definst_/live_720/key_b1500.m3u8
#EXTINF:-1 tvg-name="HBO" group-title="07 台湾",HBO
http://125.227.210.55:1003/VideoInput/play.ts
#EXTINF:-1 tvg-name="Discovery" group-title="07 台湾",Discovery
http://125.227.210.55:1004/VideoInput/play.ts
#EXTINF:-1 tvg-name="AXN" group-title="07 台湾",AXN
http://125.227.210.55:4050/VideoInput/play.ts
#EXTINF:-1 tvg-name="Animax" group-title="07 台湾",Animax
http://125.227.210.55:3056/VideoInput/play.ts
#EXTINF:-1 tvg-name="Cinemax" group-title="07 台湾",Cinemax
http://125.227.210.55:1001/VideoInput/play.ts
#EXTINF:-1 tvg-name="德国之声" group-title="08 国际",德国之声
https://dwamdstream102.akamaized.net/hls/live/2015525/dwstream102/index.m3u8
#EXTINF:-1 tvg-name="阿里郎" group-title="08 国际",阿里郎
https://amdlive-ch01-ctnd-com.akamaized.net/arirang_1ch/smil:arirang_1ch.smil/playlist.m3u8
"""
out = root / "直播可直连.m3u"
out.write_text(base.rstrip() + "\n" + extra, encoding="utf-8")
print(out.stat().st_size)
