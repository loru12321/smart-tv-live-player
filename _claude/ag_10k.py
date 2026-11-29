# -*- coding: utf-8 -*-
from androguard.core.dex import DEX

data = open(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex", "rb").read()
d = DEX(data)
n = 0
for c in d.get_classes():
    cn = c.get_name()
    if cn.startswith("Landroidx/") or cn.startswith("Landroid/") or cn.startswith("Lkotlin/") or cn.startswith("Lcom/google/"):
        continue
    for m in c.get_methods():
        code = m.get_code()
        if code is None:
            continue
        hit = False
        strs = []
        for ins in code.get_bc().get_instructions():
            name = ins.get_name()
            out = ins.get_output()
            if name.startswith("const-string") and any(k in out for k in ("回", "时移", "Seek", "seek", "节目", "快进")):
                strs.append(out[:70])
            elif name in ("const-wide/16", "const-wide/32", "const/16", "const") and (
                out.endswith(", 10000") or out.endswith(", 60000") or out.endswith(", 15000") or out.endswith(", 10000L")
            ):
                hit = True
        if hit and strs:
            print(cn, m.get_name(), strs)
            n += 1
print("shown", n)
