"""Same star-flow check on a second app: Picsart's paywall change in version 29.9.1 (released 4 May 2026, US)."""
import json
rows = [r for r in json.load(open("data/star_counts_id587366035_us.json")) if r["fmt"] == "exact"]
def near(day): return min(rows, key=lambda r: abs(int(r["ts"][:8]) - int(day)))
def win(a, b):
    ra, rb = near(a), near(b)
    d = [y - x for x, y in zip(ra["counts_5_to_1"], rb["counts_5_to_1"])]; n = sum(d)
    return {"from": ra["ts"][:8], "to": rb["ts"][:8], "n": n,
            "mean": round(sum(s * x for s, x in zip([5, 4, 3, 2, 1], d)) / n, 3), "one": round(d[4] / n, 4)}
out = {"app": "Picsart AI Photo Editor, Video (id587366035), US", "change": "version 29.9.1, released 4 May 2026",
       "before": win("20260301", "20260504"), "before_to_apr28": win("20260301", "20260428"), "after": win("20260511", "20260706"),
       "note": "Exact per-star counts start in the archived copies on 9 Apr 2026, so the before window is short."}
json.dump(out, open("data/benchmark_picsart_us.json", "w"), indent=1)
print(json.dumps(out))
