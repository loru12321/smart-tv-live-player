import gzip
import re

text = gzip.open(r"C:\Users\loru\AppData\Local\Temp\sggc-epg.gz", "rb").read().decode("utf-8", "replace")
print("chars", len(text))
i = text.find("江苏卫视")
print(text[max(0, i - 200) : i + 500])
print("---- programmes covering 13:16 ----")
pat = re.compile(
    r'<programme start="([^"]+)" stop="([^"]+)" channel="([^"]+)">\s*<title[^>]*>(.*?)</title>',
    re.S,
)
# find channel ids whose display name is 江苏卫视
ids = set(re.findall(r'<channel id="([^"]+)">\s*<display-name[^>]*>江苏卫视</display-name>', text))
print("ids", ids)
n = 0
for m in pat.finditer(text):
    if m.group(3) not in ids:
        continue
    if m.group(1)[:12] <= "202611291316" and m.group(2)[:12] >= "202611291316":
        print(m.group(1), m.group(2), m.group(4)[:40])
        n += 1
print("now hits", n)
