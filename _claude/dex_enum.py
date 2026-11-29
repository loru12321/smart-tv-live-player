# -*- coding: utf-8 -*-
"""List static fields of a named class in a dex file."""
import struct
from pathlib import Path


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def uleb(b, o):
    n = shift = 0
    while True:
        c = b[o]
        o += 1
        n |= (c & 0x7F) << shift
        if c < 128:
            return n, o
        shift += 7


def mutf8(b, o):
    # size uleb then bytes until 0
    _, o = uleb(b, o)
    end = b.index(0, o)
    return b[o:end].decode("utf-8", "replace"), end + 1


def main():
    b = Path(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex").read_bytes()
    string_ids_size = u32(b, 56)
    string_ids_off = u32(b, 60)
    type_ids_size = u32(b, 64)
    type_ids_off = u32(b, 68)
    field_ids_size = u32(b, 80)
    field_ids_off = u32(b, 84)
    class_defs_size = u32(b, 96)
    class_defs_off = u32(b, 100)

    strings = []
    for i in range(string_ids_size):
        off = u32(b, string_ids_off + i * 4)
        s, _ = mutf8(b, off)
        strings.append(s)

    types = [u32(b, type_ids_off + i * 4) for i in range(type_ids_size)]
    target = "Lcom/github/mytv/core/data/entities/actions/KeyDownAction;"
    type_idx = next(i for i, sid in enumerate(types) if strings[sid] == target)

    fields = []
    for i in range(field_ids_size):
        o = field_ids_off + i * 8
        cls, typ, name = struct.unpack_from("<HHI", b, o)
        if cls == type_idx:
            fields.append(strings[name])
    print("fields", len(fields))
    for name in fields:
        print(name)

    # also VideoPlayerSeekToMode
    target2 = "Lcom/github/mytv/core/data/entities/player/VideoPlayerSeekToMode;"
    try:
        type_idx2 = next(i for i, sid in enumerate(types) if strings[sid] == target2)
    except StopIteration:
        hits = [strings[sid] for sid in types if "SeekToMode" in strings[sid]]
        print("seek types", hits)
        return
    print("--- seek mode ---")
    for i in range(field_ids_size):
        o = field_ids_off + i * 8
        cls, typ, name = struct.unpack_from("<HHI", b, o)
        if cls == type_idx2:
            print(strings[name])


if __name__ == "__main__":
    main()
