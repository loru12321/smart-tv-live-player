import re
import pathlib

data = b"".join(p.read_bytes() for p in pathlib.Path(r"C:\Users\loru\AppData\Local\Temp\mytv-dex").glob("*.dex"))
pat = re.compile(rb"[\x20-\x7e]{4,180}")
needles = ("(b)", "(e)", "start", "end", "offset", "yyyy", "utc", "playseek", "startTime", "endTime", "timeshift", "catchup")
seen = set()
for m in pat.finditer(data):
    s = m.group().decode("ascii")
    low = s.lower()
    if any(n.lower() in low for n in needles) and ("{" in s or "catchup" in low or "playseek" in low or "timeshift" in low):
        if s not in seen:
            seen.add(s)
            print(s)
