# -*- coding: utf-8 -*-
"""Find const-string sites and nearby const literals in classes.dex."""
import struct
from pathlib import Path

data = Path(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex").read_bytes()
string_ids_size = struct.unpack_from("<I", data, 56)[0]
string_ids_off = struct.unpack_from("<I", data, 60)[0]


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
    off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
    _, off = uleb(data, off)
    end = data.index(b"\x00", off)
    return data[off:end].decode("utf-8", "replace")


needles = [
    "创建虚拟节目单",
    "直播模式：使用VirtualEpgProgrammeManager",
    "检测到普通视频URL",
    "直播回看-",
]
ids = {}
for i in range(string_ids_size):
    s = get_str(i)
    for n in needles:
        if n in s:
            ids.setdefault(n, []).append(i)
            print("STR", i, s[:120])

# scan code-ish bytes for const-string
blob = data
for n, idxs in ids.items():
    for sid in idxs:
        lo = sid & 0xFFFF
        hi = (sid >> 16) & 0xFFFF
        pat = bytes([0x1A])  # we'll search manually
        start = 0
        found = 0
        while found < 6:
            j = blob.find(bytes([0x1A]), start)
            if j < 0 or j + 4 > len(blob):
                break
            if struct.unpack_from("<H", blob, j + 2)[0] == lo and sid < 65536:
                print(f"xref {n} at {j:#x}")
                window = blob[max(0, j - 40) : j + 80]
                # print const/16 and const literals in the window as opcodes
                k = max(0, j - 40)
                while k < j + 80 and k + 2 <= len(blob):
                    op = blob[k]
                    if op == 0x13 and k + 4 <= len(blob):  # const/16
                        v = struct.unpack_from("<h", blob, k + 2)[0]
                        print(f"  const/16 {v} @ {k:#x}")
                        k += 4
                        continue
                    if op == 0x14 and k + 6 <= len(blob):  # const
                        v = struct.unpack_from("<i", blob, k + 2)[0]
                        print(f"  const {v} @ {k:#x}")
                        k += 6
                        continue
                    if op == 0x15 and k + 4 <= len(blob):  # const/high16
                        v = struct.unpack_from("<H", blob, k + 2)[0]
                        print(f"  const/high16 {v << 16} @ {k:#x}")
                        k += 4
                        continue
                    if op == 0x16 and k + 4 <= len(blob):  # const-wide/16
                        v = struct.unpack_from("<h", blob, k + 2)[0]
                        print(f"  const-wide/16 {v} @ {k:#x}")
                        k += 4
                        continue
                    if op == 0x17 and k + 6 <= len(blob):  # const-wide/32
                        v = struct.unpack_from("<i", blob, k + 2)[0]
                        print(f"  const-wide/32 {v} @ {k:#x}")
                        k += 6
                        continue
                    k += 2
                found += 1
            start = j + 1
        if sid >= 65536:
            print("jumbo needed", sid)
