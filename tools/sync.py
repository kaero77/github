"""Refresh costs from the community asset API. Review with git diff, then build."""
import json,requests
live={x["name"]:x for x in requests.get("https://api.deadlock-api.com/v1/assets/items",timeout=60).json() if x.get("name")}
d=json.load(open('data/items.json'))
for i in d["items"]:
    x=live.get(i["name"])
    if not x or not x.get("cost"): print("check by hand:",i["name"]); continue
    if x["cost"]!=i["cost"]: print(i["name"],i["cost"],"->",x["cost"])
    i["cost"]=x["cost"]; i["verified"]=True
json.dump(d,open('data/items.json','w'),indent=1)
