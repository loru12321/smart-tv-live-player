# -*- coding: utf-8 -*-
from androguard.core.dex import DEX

data = open(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex", "rb").read()
d = DEX(data)
for c in d.get_classes():
    if c.get_name() != "Li92;":
        continue
    for m in c.get_methods():
        code = m.get_code()
        if code is None:
            continue
        if m.get_name() not in ("I", "f"):
            continue
        print("====", m.get_name(), m.get_descriptor())
        for ins in code.get_bc().get_instructions():
            n = ins.get_name()
            if n.startswith("const") or "lit" in n or n.startswith("add-") or n.startswith("sub-"):
                print(f"  {n:20} {ins.get_output()[:160]}")
