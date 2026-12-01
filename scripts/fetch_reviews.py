"""Fetch the most recent App Store reviews (Apple's public RSS feed, max 500 per storefront).
Raw JSON stays in .cache/ (not published). Usage: python3 scripts/fetch_reviews.py [app_id]"""
import json, os, sys, time, urllib.request
APP = sys.argv[1] if len(sys.argv) > 1 else "1470373330"  # Remini - AI Photo Enhancer
STOREFRONTS = ("ae ag ai al am ao ar at au az bb be bf bg bh bj bm bn bo br bs bt bw by bz ca cg ch cl cn co cr cv cy cz de dk dm do dz ec ee eg es fi fj fm fr gb gd gh gm gr gt gw gy hk hn hr hu id ie il in is it jm jo jp ke kg kh kn kr kw ky kz la lb lc lk lr lt lu lv md mg mk ml mn mo mr ms mt mu mw mx my mz na ne ng ni nl no np nz om pa pe pg ph pk pl pt pw py qa ro ru sa sb sc se sg si sk sl sn sr st sv sz tc td th tj tm tn tr tt tw tz ua ug us uy uz vc ve vg vn ye za zw").split()
if len(sys.argv) > 2:  # optional subset of storefronts
    STOREFRONTS = sys.argv[2:]
out = f".cache/rss/{APP}"
os.makedirs(out, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (research; review counts)"}
for cc in STOREFRONTS:
    for page in range(1, 11):
        fn = f"{out}/{cc}_{page:02d}.json"
        if os.path.exists(fn):
            continue
        url = f"https://itunes.apple.com/{cc}/rss/customerreviews/page={page}/id={APP}/sortby=mostrecent/json"
        entries, body = [], None
        for attempt in range(4):  # the feed sometimes answers an empty page mid-way; retry before giving up
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                    body = r.read()
                entries = json.loads(body).get("feed", {}).get("entry", [])
            except Exception as e:
                print("ERR", cc, page, e, flush=True)
            if isinstance(entries, list) and len(entries) >= 2:
                break
            time.sleep(2 + 3 * attempt)
        if not isinstance(entries, list) or len(entries) < 2:
            break  # no more pages
        open(fn, "wb").write(body)
        time.sleep(0.25)
print("done", APP)
