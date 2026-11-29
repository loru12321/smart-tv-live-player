import gzip
import re

text = gzip.open(r"C:\Users\loru\AppData\Local\Temp\sggc-epg.gz", "rb").read().decode("utf-8", "replace")
print("精彩节目", text.count("精彩节目"))
# programmes on channel 江苏卫视 between 00:00 and 23:59 today
pat = re.compile(
    r'<programme start="([^"]+)" stop="([^"]+)" channel="江苏卫视">\s*<title[^>]*>(.*?)</title>',
    re.S,
)
n = 0
for m in pat.finditer(text):
    if m.group(1).startswith("20261129"):
        if n < 15 or "精彩" in m.group(3) or m.group(1) <= "20261129132100" <= m.group(2):
            print(m.group(1), m.group(2), m.group(3)[:30])
        n += 1
print("today count", n)
