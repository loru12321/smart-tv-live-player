# -*- coding: utf-8 -*-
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
    if i < 0 or i >= string_ids_size:
        return "?"
    off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
    _, off = uleb(data, off)
    end = data.index(b"\x00", off)
    return data[off:end].decode("utf-8", "replace")


def u16(p):
    return struct.unpack_from("<H", data, p)[0]


def s16(p):
    return struct.unpack_from("<h", data, p)[0]


def u32(p):
    return struct.unpack_from("<I", data, p)[0]


start, end = 0x4EB100, 0x4EB280
p = start
while p < end:
    op = data[p]
    line = f"{p:#x}  {op:02x}"
    # default 1 unit
    n = 1
    if op == 0x00:
        line += " nop"
    elif op == 0x01:
        line += " move"
        n = 1
    elif op == 0x0E:
        line += f" return-void"
    elif op == 0x0F:
        a = data[p + 1]
        line += f" return v{a}"
    elif op == 0x12:
        a = data[p + 1] & 0xF
        b = (data[p + 1] >> 4) & 0xF
        vb = b if b < 8 else b - 16
        line += f" const/4 v{a}, #{vb}"
    elif op == 0x13:
        a = data[p + 1]
        b = s16(p + 2)
        line += f" const/16 v{a}, #{b}"
        n = 2
    elif op == 0x14:
        a = data[p + 1]
        b = struct.unpack_from("<i", data, p + 2)[0]
        line += f" const v{a}, #{b}"
        n = 3
    elif op == 0x15:
        a = data[p + 1]
        b = s16(p + 2)
        line += f" const/high16 v{a}, #{b << 16}"
        n = 2
    elif op == 0x16:
        a = data[p + 1]
        b = s16(p + 2)
        line += f" const-wide/16 v{a}, #{b}"
        n = 2
    elif op == 0x17:
        a = data[p + 1]
        b = struct.unpack_from("<i", data, p + 2)[0]
        line += f" const-wide/32 v{a}, #{b}"
        n = 3
    elif op == 0x18:
        a = data[p + 1]
        b = struct.unpack_from("<q", data, p + 2)[0]
        line += f" const-wide v{a}, #{b}"
        n = 5
    elif op == 0x1A:
        a = data[p + 1]
        b = u16(p + 2)
        line += f" const-string v{a}, \"{get_str(b)[:80]}\""
        n = 2
    elif op == 0x1B:
        a = data[p + 1]
        b = u32(p + 2)
        line += f" const-string/jumbo v{a}, \"{get_str(b)[:80]}\""
        n = 3
    elif op == 0x22:
        a = data[p + 1]
        b = u16(p + 2)
        line += f" new-instance v{a}, type@{b}"
        n = 2
    elif op in (0x6E, 0x6F, 0x70, 0x71, 0x72):
        names = {0x6E: "invoke-virtual", 0x6F: "invoke-super", 0x70: "invoke-direct", 0x71: "invoke-static", 0x72: "invoke-interface"}
        argc = data[p + 1] >> 4
        mid = u16(p + 2)
        line += f" {names[op]} meth@{mid} argc={argc}"
        n = 3
    elif op == 0x0C:
        line += " move-result"
    elif op == 0x0A:
        line += " move-result-object"
    elif op == 0x0B:
        line += " move-result-wide"
    elif op == 0x28:
        line += " goto"
    elif op == 0x29:
        off = s16(p + 2)
        line += f" goto/16 {off:+d}"
        n = 2
    elif op in (0x32, 0x33, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39):
        names = {0x32: "if-eq", 0x33: "if-ne", 0x34: "if-lt", 0x35: "if-ge", 0x36: "if-gt", 0x37: "if-le", 0x38: "if-eqz", 0x39: "if-nez"}
        line += f" {names[op]}"
        n = 2
    elif op in (0x3A, 0x3B, 0x3C, 0x3D):
        names = {0x3A: "if-ltz", 0x3B: "if-gez", 0x3C: "if-gtz", 0x3D: "if-lez"}
        line += f" {names[op]}"
        n = 2
    elif op == 0x54:
        line += " iget"
        n = 2
    elif op == 0x52:
        line += " iget-object"
        n = 2
    elif op == 0x59:
        line += " iput"
        n = 2
    elif op == 0x5B:
        line += " iput-object"
        n = 2
    elif op == 0x60:
        line += " sget"
        n = 2
    elif op == 0x62:
        line += " sget-object"
        n = 2
    elif op == 0x90:
        line += " add-int"
    elif op == 0xD8:
        dst = data[p + 1]
        src = data[p + 2]
        lit = struct.unpack_from("<b", data, p + 3)[0]
        line += f" add-int/lit8 v{dst}, v{src}, #{lit}"
        n = 2
    elif op == 0xD0:
        dst = data[p + 1]
        lit = s16(p + 2)
        line += f" add-int/lit16 v{dst}, #{lit}"
        n = 2
    elif op == 0xD8:
        n = 2
    else:
        # show raw units
        line += f" raw {u16(p):04x}"
    # fix the botched d8
    print(line)
    p += n * 2
