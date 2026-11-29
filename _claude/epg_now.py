import gzip
import re

text = gzip.open(r"C:\Users\loru\AppData\Local\Temp\epg.gz", "rb").read().decode("utf-8", "replace")
# programmes whose channel is 江苏卫视高清 and that cover 202611291300-1330
pat = re.compile(
    r'<programme start="(\d+) \+0800" stop="(\d+) \+0800" channel="江苏卫视高清">\s*<title lang="zh">(.*?)</title>',
    re.S,
)
hit = 0
for m in pat.finditer(text):
    start, stop, title = m.group(1), m.group(2), m.group(3)
    if start <= "20261129132000" and stop >= "20261129130000":
        print(start, stop, title)
        hit += 1
print("hits", hit)
