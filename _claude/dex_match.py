import re
import pathlib

data = b"".join(p.read_bytes() for p in pathlib.Path(r"C:\Users\loru\AppData\Local\Temp\mytv-dex").glob("*.dex"))
pat = re.compile(rb"(?:[\x20-\x7e]|[\xe0-\xef][\x80-\xbf]{2}){4,100}")
seen = set()
for m in pat.finditer(data):
    s = m.group().decode("utf-8", "ignore")
    if any(k in s for k in ("匹配", "标准名", "confidence", "standardName", "tvgID", "epgId", "别名")):
        if s not in seen:
            seen.add(s)
            print(s)
