# -*- coding: utf-8 -*-
from androguard.core.dex import DEX

data = open(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex", "rb").read()
d = DEX(data)
for c in d.get_classes():
    if c.get_name() != "Lri4;":
        continue
    for m in c.get_methods():
        if m.get_name() != "R0":
            continue
        for ins in m.get_code().get_bc().get_instructions():
            n = ins.get_name()
            if n.startswith("const") or n.startswith("add-") or n.startswith("sub-") or n.startswith("mul-") or n.startswith("div-") or "lit" in n or n.startswith("if-") or n.startswith("cmp"):
                print(f"{n:22} {ins.get_output()}")
