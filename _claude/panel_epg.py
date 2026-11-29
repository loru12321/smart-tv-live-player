import json, re
html = open(r"C:\Users\loru\AppData\Local\Temp\panel.html", encoding="utf-8").read()
m = re.search(r'<script id="ng-state" type="application/json">(.*?)</script>', html)
blob = json.dumps(json.loads(m.group(1)), ensure_ascii=False)
j = blob.find('"EPG":')
print(blob[j:j+2500])
