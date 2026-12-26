import json
d = json.load(open("/root/cios/state/model-usage.json"))
r = d.get("xai", {})
print(r.get("count", 0), r.get("benched", False))
