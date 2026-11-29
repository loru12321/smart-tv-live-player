# -*- coding: utf-8 -*-
import struct
from pathlib import Path

data = Path(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex").read_bytes()
string_ids_off = struct.unpack_from("<I", data, 60)[0]
string_ids_size = struct.unpack_from("<I", data, 56)[0]


def uleb(buf, off):
    n = shift = 0
    while True:
        b = buf[off]
        off += 1
        n |= (b & 0x7F) << shift
        if b < 0x80:
            return n, off
        shift += 7


def get_str(i):
    if not 0 <= i < string_ids_size:
        return "?"
    off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
    _, off = uleb(data, off)
    end = data.index(b"\x00", off)
    return data[off:end].decode("utf-8", "replace")


hits = []
p = 0
while True:
    j = data.find(b"\x13", p)
    if j < 0 or j + 4 > len(data):
        break
    lit = struct.unpack_from("<h", data, j + 2)[0]
    if lit in (10000, 15000, 30000, -10000, 10):
        hits.append((j, lit))
    p = j + 1
print("const/16 hits", len(hits))
# keep those with a const-string within 64 bytes
shown = 0
for j, lit in hits:
    window = data[j : j + 80]
    k = 0
    strs = []
    while k + 4 <= len(window):
        if window[k] == 0x1A:
            sid = struct.unpack_from("<H", window, k + 2)[0]
            s = get_str(sid)
            if any("\u4e00" <= c <= "\u9fff" for c in s) or "seek" in s.lower() or "Time" in s or "start" in s:
                strs.append(s[:60])
        k += 2
    if strs:
        print(hex(j), lit, strs)
        shown += 1
print("shown", shown)
