import re
import pathlib

data = pathlib.Path(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex").read_bytes()
pat = re.compile(rb"(?:[\x20-\x7e]|[\xe0-\xef][\x80-\xbf]{2}){3,80}")
seen = set()
for m in pat.finditer(data):
    s = m.group().decode("utf-8", "ignore")
    if any(k in s for k in ("catchup", "tvg", "epgId", "epgChannel", "channelNumber", "groupName", "logo", "programme")):
        if s not in seen and not s.startswith("CREATE") and not s.startswith("INSERT") and "index_" not in s:
            seen.add(s)
            print(s)
