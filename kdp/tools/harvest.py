import json, sys, os, urllib.parse, subprocess
out = sys.argv[1]; os.makedirs(out + "/meta", exist_ok=True)
queries = ["main street", "general store", "soda fountain", "barber shop", "drugstore", "movie theater",
           "post office", "filling station", "diner", "county fair", "parade", "hardware store", "bakery",
           "ice cream", "five and ten", "church supper", "town square", "grocery store", "railroad station", "school children"]
seen, items = set(), []
for q in queries:
    url = "https://www.loc.gov/collections/fsa-owi-black-and-white-negatives/?fo=json&c=40&q=" + urllib.parse.quote(q)
    f = f"{out}/meta/{q.replace(' ','_')}.json"
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        subprocess.run(["curl", "-s", "--max-time", "90", url, "-o", f])
    try: d = json.load(open(f))
    except Exception: print("fail", q); continue
    for r in d.get("results", []):
        if r.get("unrestricted") is not True and str(r.get("unrestricted")) != "True": continue
        imgs = [u.split("#")[0] for u in r.get("image_url", []) if u.endswith(("jpg",)) or ".jpg#" in u]
        if not imgs or r["id"] in seen: continue
        seen.add(r["id"])
        items.append({"q": q, "id": r["id"], "title": r.get("title", ""), "date": r.get("date", ""), "thumb": imgs[0], "imgs": imgs,
                      "photographer": (r.get("contributor") or [""])[0]})
json.dump(items, open(out + "/candidates.json", "w"), indent=1)
print(len(items), "candidates")
