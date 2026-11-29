# -*- coding: utf-8 -*-
"""Point Taiwan and Phoenix channels at streams the TV can fetch."""
import json
import subprocess
from pathlib import Path

ADB = str(Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe")
TV = "192.168.1.10:5555"
TMP = Path.home() / "AppData/Local/Temp"
TVBS_ASIA = "http://38.64.72.148/hls/modn/list/4005/chunklist1.m3u8"

OLD_BAD = (
    "var __BAD=/wouu\\.net|m16tv\\.cfd|ttkx\\.cc|smt\\.php|litv\\.zapi|"
    "37\\.27\\.111\\.214|122\\.117\\.71\\.103|wanfudaluye|hkstv\\.tv|"
    "163189\\.xyz|cdn\\.132\\.us\\.kg/i;"
)
NEW_BAD = (
    "var __BAD=/wouu\\.net|m16tv\\.cfd|ttkx\\.cc|smt\\.php|litv\\.zapi|"
    "37\\.27\\.111\\.214|122\\.117\\.71\\.103|wanfudaluye|hkstv\\.tv|"
    "163189\\.xyz|cdn\\.132\\.us\\.kg|61\\.221\\.215\\.25|jdshipin\\.com|"
    "198\\.16\\.|221\\.7\\.175\\.154|101\\.35\\.240\\.114|f13h\\.mine\\.nu|"
    "live4play\\.uk|111yao\\.cn|iot-mqqt/i;"
)
REWRITE = r"""
function __setUrl(ch, url){
  for(var k in ch){
    if(/logo|epg|tvg/i.test(k)) continue;
    var v=ch[k];
    if(typeof v==='string' && /^(https?|rtmp):/.test(v)) ch[k]=url;
    else if(v && typeof v==='object' && v.value && v.value.length && v.value[0] && typeof v.value[0].url==='string') v.value[0].url=url;
  }
}
function __rewrite(list){
  (list||[]).forEach(function(ch){
    var n=String(ch.name||''), url=null;
    if(/凤凰|鳳凰/.test(n) && /中文/.test(n)) url='http://43.152.224.209/qctv.fengshows.cn/live/0701pcc72.flv';
    else if(/凤凰|鳳凰/.test(n) && /资讯|資訊/.test(n)) url='http://43.152.224.209/qctv.fengshows.cn/live/0701pin72.flv';
    else if(/凤凰|鳳凰/.test(n) && /香港/.test(n)) url='http://43.152.224.209/qctv.fengshows.cn/live/0701phk72.flv';
    else if(/台视新|台視新聞/.test(n)) url='http://38.64.72.148/hls/modn/list/4013/chunklist1.m3u8';
    else if(/^民视$|^民視$|民视新闻|民視新聞/.test(n)) url='http://38.64.72.148/hls/modn/list/4012/chunklist1.m3u8';
    else if(/TVBS/i.test(n) && /亚洲|亞洲|Asia/i.test(n)) url='http://38.64.72.148/hls/modn/list/4005/chunklist1.m3u8';
    if(url) __setUrl(ch, url);
  });
  return list;
}
function __reachable(ch){
  var s='';
  for(var k in ch){
    if(/logo|epg|tvg/i.test(k)) continue;
    if(typeof ch[k]==='string' && /^(https?|rtmp):/.test(ch[k])) s+=ch[k];
  }
  return /43\.152\.224\.209|38\.64\.72\.148/.test(s);
}
"""
INJECT = """
  var __asia=false;
  for(var __i=0;__i<tw.length;__i++){ if(tw[__i].name==='TVBS亚洲') __asia=true; }
  if(!__asia && tw.length){
    var __c={};
    for(var __k in tw[0]) __c[__k]=tw[0][__k];
    __c.name='TVBS亚洲'; __c.channelNumber=96; __c[GK]='台湾台';
    __setUrl(__c,'http://38.64.72.148/hls/modn/list/4005/chunklist1.m3u8');
    tw.push(__c);
  }
  hk=hk.filter(__reachable);
  tw=tw.filter(__reachable);
"""


def adb(*args, timeout=60):
    result = subprocess.run([ADB, "-s", TV, *args], capture_output=True, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace") or result.stdout)
    return result


def panel(path, payload):
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    head = (
        f"POST {path} HTTP/1.0\r\n"
        "Host: localhost\r\n"
        "Content-Type: application/json; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n\r\n"
    ).encode("ascii")
    req = TMP / "mytv-post.bin"
    req.write_bytes(head + body)
    adb("push", str(req), "/data/local/tmp/mytv-post.bin")
    adb(
        "shell",
        "/system/bin/busybox nc -w 25 127.0.0.1 10591 "
        "< /data/local/tmp/mytv-post.bin > /data/local/tmp/mytv-post-resp.bin",
        timeout=40,
    )
    adb("pull", "/data/local/tmp/mytv-post-resp.bin", str(TMP / "mytv-post-resp.bin"))
    data = (TMP / "mytv-post-resp.bin").read_bytes()
    status = data.split(b"\r\n", 1)[0].decode("ascii", "replace")
    resp = data.split(b"\r\n\r\n", 1)[-1]
    return status, resp


def patch(js, inject):
    if OLD_BAD not in js:
        raise SystemExit("transform marker missing")
    js = js.replace(OLD_BAD, NEW_BAD, 1)
    js = js.replace("function __dropBad(list){", REWRITE + "function __dropBad(list){", 1)
    js = js.replace("list=__dropBad(list);", "list=__dropBad(__rewrite(list));", 1)
    if inject:
        needle = "  hk.sort(function(a,b){return a.channelNumber-b.channelNumber;});"
        if needle not in js:
            raise SystemExit("sort marker missing")
        js = js.replace(needle, INJECT + needle, 1)
    return js


def main():
    cfg = json.loads((TMP / "mytv-now.json").read_text(encoding="utf-8"))
    sources = []
    for source in cfg["iptvSourceList"]["value"]:
        if source.get("name") == "港澳台·国际可直连":
            continue
        if source.get("sourceType") == 4:
            source["aggregateSources"] = [
                item
                for item in source.get("aggregateSources") or []
                if item.get("name") != "港澳台·国际可直连"
            ]
        js = source.get("transformJs") or ""
        if "②港澳台" in source.get("name", "") or source.get("name", "").startswith("④"):
            source["transformJs"] = patch(js, inject="②港澳台" in source.get("name", ""))
            source["httpUserAgent"] = "Mytv.Android"
        sources.append(source)
    cfg["iptvSourceList"] = {"value": sources}
    cfg["iptvSourceCurrentIdx"] = 0
    last = cfg["iptvChannelLastPlay"]
    last["name"] = "TVBS亚洲"
    last["standardName"] = "TVBS亚洲"
    last["epgName"] = "TVBS亚洲"
    last["channelNumber"] = 96
    line = last["lineList"]["value"][0]
    line["url"] = TVBS_ASIA
    line["httpUserAgent"] = "Mytv.Android"
    status, resp = panel("/api/configs", cfg)
    print(status, resp[:180])


if __name__ == "__main__":
    main()
