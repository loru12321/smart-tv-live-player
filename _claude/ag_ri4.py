# -*- coding: utf-8 -*-
from androguard.core.dex import DEX

data = open(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex", "rb").read()
d = DEX(data)
for c in d.get_classes():
    if c.get_name() != "Lri4;":
        continue
    for m in c.get_methods():
        code = m.get_code()
        if code is None:
            continue
        consts = []
        strs = []
        for ins in code.get_bc().get_instructions():
            n = ins.get_name()
            if n.startswith("const"):
                out = ins.get_output()
                if "string" in n:
                    if any(k in out for k in ("回看", "时移", "seek", "Seek", "节目", "start", "URL")):
                        strs.append(out[:70])
                else:
                    consts.append(out)
        print(m.get_name(), m.get_descriptor(), "consts", consts[:12], "strs", strs[:4])
