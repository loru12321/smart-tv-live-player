# -*- coding: utf-8 -*-
import struct
from pathlib import Path

data = Path(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex").read_bytes()
# const-wide/16: 16 AA BBBB
p = 0
hits = []
while True:
    j = data.find(b"\x16", p)
    if j < 0 or j + 4 > len(data):
        break
    lit = struct.unpack_from("<h", data, j + 2)[0]
    if lit in (10000, 15000, 30000, 5000, 8000, 20000, 60000, 3000, 1000):
        hits.append((j, lit, "wide16"))
    p = j + 1
# const-wide/32
p = 0
while True:
    j = data.find(b"\x17", p)
    if j < 0 or j + 6 > len(data):
        break
    lit = struct.unpack_from("<i", data, j + 2)[0]
    if lit in (10000, 15000, 30000, 5000, 60000, 120000, 180000, 300000, 600000, 10000):
        hits.append((j, lit, "wide32"))
    p = j + 1
print("hits", len(hits))
for h in hits[:80]:
    print(hex(h[0]), h[1], h[2])
