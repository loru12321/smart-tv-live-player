# -*- coding: utf-8 -*-
from collections import defaultdict
from pathlib import Path

text = Path(r"C:\Users\loru\Desktop\电视\山东移动直播.m3u").read_text(encoding="utf-8", errors="replace").splitlines()
groups = defaultdict(list)
name = None
group = ""
for line in text:
    if line.startswith("#EXTINF"):
        group = ""
        if 'group-title="' in line:
            group = line.split('group-title="', 1)[1].split('"', 1)[0]
        name = line.split(",", 1)[-1].strip()
    elif line.startswith("http") and name:
        groups[group].append(name)
        name = None
print("groups", len(groups), "channels", sum(len(v) for v in groups.values()))
for g, names in groups.items():
    uniq = []
    for n in names:
        if n not in uniq:
            uniq.append(n)
    print("[%s] %d" % (g, len(uniq)))
    print("  " + " / ".join(uniq))
