# -*- coding: utf-8 -*-
import json
from pathlib import Path

TMP = Path.home() / "AppData/Local/Temp"
d = json.loads((TMP / "mytv-live.json").read_text(encoding="utf-8"))
src = d["iptvSourceList"]["value"]
js = src[4]["transformJs"]
old = (
    "var OPERA=['梨园','睛彩广场舞','书画','武术世界','快乐垂钓','CHC家庭影院',"
    "'CHC动作电影','CHC影迷电影','精彩影视','都市剧场','法治天地','纪实科教',"
    "'金鹰纪实','求索纪录','环球旅游','中国交通','文物宝库','生活时尚','乐游','金色学堂'];"
)
extra = (
    "\nvar TOPIC=['东方财经','汽摩','游戏风云','电影大片','短剧','影视解说',"
    "'睛彩竞技','睛彩篮球','睛彩青少'];\n"
    "var EDU=['CETV-1','CETV-2','CETV-4','CGTN','CGTN纪录'];"
)
if old not in js:
    raise SystemExit("opera marker missing")
js = js.replace(old, old + extra, 1)
js = js.replace(
    "var city=[],opera=[],kids=[],county=[],seen={};",
    "var city=[],opera=[],kids=[],topic=[],edu=[],county=[],seen={};",
    1,
)
needle = "if((i=KIDS.indexOf(n))>=0){ ch[GK]='少儿'; ch.channelNumber=200+i; kids.push(ch); return; }"
insert = (
    needle
    + "\n    if((i=TOPIC.indexOf(n))>=0){ ch[GK]='专题'; ch.channelNumber=230+i; topic.push(ch); return; }"
    + "\n    if((i=EDU.indexOf(n))>=0){ ch[GK]='教育'; ch.channelNumber=250+i; edu.push(ch); return; }"
)
if needle not in js:
    raise SystemExit("kids marker missing")
js = js.replace(needle, insert, 1)
js = js.replace(
    "return city.concat(opera,kids,county);",
    "topic.sort(byNo); edu.sort(byNo);\n  return city.concat(opera,kids,topic,edu,county);",
    1,
)
src[4]["transformJs"] = js

drop = ("②港澳台+台湾主源（IPv4日更）", "④香港日检源")
kept = []
for source in src:
    if source.get("name") in drop:
        continue
    if source.get("sourceType") == 4:
        source["aggregateSources"] = [
            item
            for item in source.get("aggregateSources") or []
            if item.get("name") not in drop
        ]
    kept.append(source)
d["iptvSourceList"] = {"value": kept}

hist = d.get("iptvChannelHistoryList", {}).get("value") or []


def domestic(item):
    lines = (item.get("lineList") or {}).get("value") or [{}]
    url = lines[0].get("url") or ""
    return "chinamobile.com" in url


d["iptvChannelHistoryList"] = {"value": [item for item in hist if domestic(item)]}
cctv = next(item for item in hist if item.get("name") == "CCTV-1 综合")
d["iptvChannelLastPlay"] = cctv
d["classicPanelLastSelectedGroupName"] = "央视"

body = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
head = (
    "POST /api/configs HTTP/1.0\r\n"
    "Host: localhost\r\n"
    "Content-Type: application/json; charset=utf-8\r\n"
    "Content-Length: %d\r\n"
    "Connection: close\r\n\r\n" % len(body)
).encode("ascii")
(TMP / "mytv-post.bin").write_bytes(head + body)
print("children", [c["name"] for c in kept[0]["aggregateSources"]])
print("sources", [s["name"] for s in kept])
print("history", len(d["iptvChannelHistoryList"]["value"]))
print("bytes", len(body))
