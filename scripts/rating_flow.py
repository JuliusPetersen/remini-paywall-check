"""Ratings over time from archived App Store pages.
New page format: exact per-star counts. Old format: exact total, per-star shares rounded to whole percent.
Writes data/star_counts_<cc>.json and prints the mix of ratings added between snapshots."""
import glob, gzip, json, os, re, sys
CC = sys.argv[1] if len(sys.argv) > 1 else "us"  # or a folder name under .cache/wb, e.g. id587366035_us
NEW = re.compile(r'"ratingAverage":([\d.]+),"totalNumberOfRatings":(\d+),"context":"productPage","ratingCounts":\[([\d,]+)\]')
OLD_TOTAL = re.compile(r'"aggregateRating":\{"@type":"AggregateRating","ratingValue":([\d.]+),"reviewCount":(\d+)\}')
OLD_BARS = re.compile(r'star-bar-graph__bar__foreground-bar" style="width: ?([\d.]+)%')
rows = []
for fn in sorted(glob.glob(f".cache/wb/{CC}/*.html")):
    raw = open(fn, "rb").read()
    if raw[:2] == b"\x1f\x8b":  # the archive sometimes serves gzip without decoding
        raw = gzip.decompress(raw)
    s = raw.decode("utf-8", "ignore")
    ts = os.path.basename(fn)[:14]
    m = NEW.search(s)
    if m:
        rows.append({"ts": ts, "fmt": "exact", "avg": float(m.group(1)), "total": int(m.group(2)),
                     "counts_5_to_1": [int(x) for x in m.group(3).split(",")]})
        continue
    m, bars = OLD_TOTAL.search(s), [float(x) for x in OLD_BARS.findall(s)[:5]]
    if m and len(bars) == 5:
        rows.append({"ts": ts, "fmt": "percent", "avg": float(m.group(1)), "total": int(m.group(2)), "pct_5_to_1": bars})
json.dump(rows, open(f"data/star_counts_{CC}.json", "w"), indent=0)
if __name__ == "__main__":
    for a, b in zip(rows, rows[1:]):
        n = b["total"] - a["total"]
        days = (int(b["ts"][:8]) and 1)
        line = f'{a["ts"][:8]} -> {b["ts"][:8]} {a["fmt"][0]}{b["fmt"][0]}  +{n:6d}'
        if a["fmt"] == b["fmt"] == "exact" and n > 0:
            d = [y - x for x, y in zip(a["counts_5_to_1"], b["counts_5_to_1"])]
            mean = sum(s * x for s, x in zip([5, 4, 3, 2, 1], d)) / n
            line += f'  mean {mean:.2f}  5* {100*d[0]/n:5.1f}%  1* {100*d[4]/n:5.1f}%'
        print(line)
