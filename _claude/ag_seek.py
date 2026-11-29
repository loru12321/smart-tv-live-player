# -*- coding: utf-8 -*-
from androguard.core.dex import DEX

data = open(r"C:\Users\loru\AppData\Local\Temp\mytv-dex\classes.dex", "rb").read()
d = DEX(data)
target = "直播回看-"
for s in d.get_strings():
    if target in s:
        print("string", s)
        # xrefs
        try:
            xrefs = d.get_string_analysis()  # may not exist
        except Exception as e:
            print("no analysis", type(e))
        break

# walk methods in likely classes
needles = ("Programme", "Catchup", "Seek", "Timeshift", "VideoPlayer", "Epg")
count = 0
for c in d.get_classes():
    name = c.get_name()
    if not any(n in name for n in needles):
        continue
    if "androidx" in name or "media3" in name:
        continue
    count += 1
    if count <= 80:
        print(name)
print("classes", count)
