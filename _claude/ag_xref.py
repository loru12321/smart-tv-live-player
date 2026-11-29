# -*- coding: utf-8 -*-
from androguard.core.dex import DEX

data = open(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex", "rb").read()
d = DEX(data)
needles = ("直播回看-", "创建虚拟节目单", "检测到普通视频URL")
hits = []
for c in d.get_classes():
    for m in c.get_methods():
        code = m.get_code()
        if code is None:
            continue
        for ins in code.get_bc().get_instructions():
            name = ins.get_name()
            if not name.startswith("const-string"):
                continue
            out = ins.get_output()
            if any(n in out for n in needles):
                hits.append((c.get_name(), m.get_name(), m.get_descriptor(), out[:80]))
                break
print("methods", len(hits))
for h in hits:
    print(h[0], h[1], h[2])
    print(" ", h[3])
