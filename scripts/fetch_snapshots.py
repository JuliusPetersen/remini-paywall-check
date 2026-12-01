"""Download one archived copy per day of the Remini App Store page from the Internet Archive.
Raw HTML stays in .cache/; scripts/rating_flow.py parses the star counts."""
import json, os, re, sys, time, urllib.request
CC = sys.argv[1] if len(sys.argv) > 1 else "us"
PAGE = f"apps.apple.com/{CC}/app/remini-ai-photo-enhancer/id1470373330"
UA = {"User-Agent": "Mozilla/5.0 (research; rating history)"}
os.makedirs(f".cache/wb/{CC}", exist_ok=True)
def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:
            time.sleep(5 * (i + 1))
    return None
cdx = get(f"https://web.archive.org/cdx/search/cdx?url={PAGE}&from=20240101&output=json&fl=timestamp,original,statuscode&filter=statuscode:200")
rows = json.loads(cdx)[1:]
byday = {}
for ts, orig, _ in rows:
    if "?" in orig:  # skip see-all and other query variants
        continue
    byday.setdefault(ts[:8], ts)
for day, ts in sorted(byday.items()):
    fn = f".cache/wb/{CC}/{ts}.html"
    if not os.path.exists(fn):
        body = get(f"https://web.archive.org/web/{ts}id_/https://{PAGE}")
        if not body:
            print("miss", ts, flush=True); continue
        open(fn, "wb").write(body)
        time.sleep(3)
print("done", CC, len(byday), "days; parse with scripts/rating_flow.py")
