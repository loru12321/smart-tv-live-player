# -*- coding: utf-8 -*-
from collections import Counter
from pathlib import Path

text = Path(r"C:\Users\loru\AppData\Local\Temp\ipv4.m3u").read_text(encoding="utf-8").splitlines()
c = Counter()
for line in text:
    if "group-title=" in line:
        g = line.split('group-title="', 1)[1].split('"', 1)[0]
        c[g] += 1
for k, v in c.most_common():
    print(v, k)
