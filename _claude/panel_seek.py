import json, re
html = open(r"C:\Users\loru\AppData\Local\Temp\panel.html", encoding="utf-8").read()
m = re.search(r'<script id="ng-state" type="application/json">(.*?)</script>', html)
data = json.loads(m.group(1))
blob = json.dumps(data, ensure_ascii=False)
j = blob.find("EPG_TIMELINE_DESC")
print(blob[j:j+800])
print("====")
j = blob.find("SEEK_TO_MODE")
print(blob[j:j+600])
raise SystemExit
for key in ["SEEK", "RELOAD", "TIMESHIFT", "TIME_SHIFT", "CATCHUP", "REPLAY", "PLTV", "TVOD", "快进", "回退", "时移"]:
    i = 0
    c = 0
    while c < 6:
        j = blob.find(key, i)
        if j < 0:
            break
        print(blob[max(0, j - 60) : j + 140])
        print("---")
        i = j + len(key)
        c += 1
