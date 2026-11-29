from pathlib import Path
import re


root = Path(__file__).parent
source = root / "山东移动直播.m3u"
target = root / "中国直播_央视卫视地方.m3u"

lines = source.read_text(encoding="utf-8-sig").splitlines()
header = [lines[0]]
blocks = []
block = None
for line in lines[1:]:
    if line.startswith("#EXTINF:"):
        if block:
            blocks.append(block)
        block = [line]
    elif block is not None:
        block.append(line)
if block:
    blocks.append(block)

regions = [
    "市级频道", "济南", "青岛", "淄博", "枣庄", "东营", "烟台", "潍坊",
    "济宁", "泰安", "威海", "日照", "临沂", "德州", "聊城", "滨州", "菏泽",
]


def group_for(entry):
    info = entry[0]
    match = re.search(r'group-title="([^"]+)"', info)
    if not match:
        raise ValueError(f"No group title: {info}")
    old = match.group(1)
    name = info.rsplit(",", 1)[-1].strip()
    if old == "央视频道":
        return (0, 0, "01 央视频道")
    if old == "卫视频道" or name == "山东卫视":
        return (1, 0, "02 省级卫视")
    if old == "山东频道":
        return (2, 0, "03 山东频道")
    if old in regions:
        return (3, regions.index(old), f"04 地方台·{old}")
    return (4, 0, f"05 {old}")


ordered = []
for index, entry in enumerate(blocks):
    rank, subrank, group = group_for(entry)
    updated = entry.copy()
    updated[0] = re.sub(r'group-title="[^"]+"', f'group-title="{group}"', updated[0])
    ordered.append((rank, subrank, index, updated))

ordered.sort(key=lambda item: item[:3])
output = header + [line for _, _, _, entry in ordered for line in entry]
target.write_text("\n".join(output).rstrip() + "\n", encoding="utf-8")
print(f"Wrote {len(ordered)} channels to {target}")
