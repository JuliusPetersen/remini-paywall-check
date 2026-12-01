"""Flatten cached RSS review pages into one table (data/reviews.jsonl is NOT published; it holds user text)."""
import glob, json, os, sys
APP = sys.argv[1] if len(sys.argv) > 1 else "1470373330"
rows, seen = [], set()
for fn in sorted(glob.glob(f".cache/rss/{APP}/*.json")):
    cc = os.path.basename(fn).split("_")[0]
    try:
        entries = json.load(open(fn)).get("feed", {}).get("entry", [])
    except Exception:
        continue
    if isinstance(entries, dict):
        entries = [entries]
    for e in entries:
        if "im:rating" not in e:
            continue  # first entry of old feeds is the app itself
        rid = e["id"]["label"]
        if rid in seen:
            continue
        seen.add(rid)
        rows.append({
            "id": rid, "cc": cc, "date": e["updated"]["label"][:10],
            "stars": int(e["im:rating"]["label"]), "version": e.get("im:version", {}).get("label"),
            "title": e["title"]["label"], "text": e["content"]["label"],
        })
os.makedirs(".cache/derived", exist_ok=True)
with open(".cache/derived/reviews.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "reviews from", len({r['cc'] for r in rows}), "storefronts")
