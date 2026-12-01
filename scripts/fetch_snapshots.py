"""Download one archived copy per day of the Remini App Store page from the Internet Archive.
Raw HTML stays in .cache/; scripts/rating_flow.py parses the star counts."""
import json, os, re, sys, time, urllib.request
# usage: fetch_snapshots.py [cc] [app-path] [from YYYYMMDD] [to YYYYMMDD] [every Nth day]
CC = sys.argv[1] if len(sys.argv) > 1 else "us"
APP = sys.argv[2] if len(sys.argv) > 2 else "remini-ai-photo-enhancer/id1470373330"
FROM = sys.argv[3] if len(sys.argv) > 3 else "20240101"
TO = sys.argv[4] if len(sys.argv) > 4 else "20991231"
STEP = int(sys.argv[5]) if len(sys.argv) > 5 else 1
PAGE = f"apps.apple.com/{CC}/app/{APP}"
NAME = APP.split("/")[-1]
UA = {"User-Agent": "Mozilla/5.0 (research; rating history)"}
OUT = f".cache/wb/{CC}" if NAME == "id1470373330" else f".cache/wb/{NAME}_{CC}"
os.makedirs(OUT, exist_ok=True)
def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:
            time.sleep(5 * (i + 1))
    return None
cdx = get(f"https://web.archive.org/cdx/search/cdx?url={PAGE}&from={FROM}&to={TO}&output=json&fl=timestamp,original,statuscode&filter=statuscode:200")
rows = json.loads(cdx)[1:]
byday = {}
for ts, orig, _ in rows:
    if "?" in orig:  # skip see-all and other query variants
        continue
    byday.setdefault(ts[:8], ts)
for k, (day, ts) in enumerate(sorted(byday.items())):
    if k % STEP:
        continue
    fn = f"{OUT}/{ts}.html"
    if not os.path.exists(fn):
        body = get(f"https://web.archive.org/web/{ts}id_/https://{PAGE}")
        if not body:
            print("miss", ts, flush=True); continue
        open(fn, "wb").write(body)
        time.sleep(3)
print("done", CC, len(byday), "days; parse with scripts/rating_flow.py")
