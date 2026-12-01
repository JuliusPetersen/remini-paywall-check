"""Star mix of new US ratings before and after the change, from exact per-star counts (data/star_counts_us.json)."""
import json, math
rows = {r["ts"][:8]: r for r in json.load(open("data/star_counts_us.json")) if r["fmt"] == "exact"}
def window(a, b):
    ca, cb = rows[a]["counts_5_to_1"], rows[b]["counts_5_to_1"]
    return [y - x for x, y in zip(ca, cb)]
def summary(d):
    n = sum(d); stars = [5, 4, 3, 2, 1]
    mean = sum(s * x for s, x in zip(stars, d)) / n
    var = sum(x * (s - mean) ** 2 for s, x in zip(stars, d)) / n
    return {"n": n, "mean": round(mean, 3), "se": round(math.sqrt(var / n), 4),
            "shares_5_to_1": [round(x / n, 4) for x in d], "counts_5_to_1": d}
# Apple removed about 1,500 ratings between 2 and 14 August 2026 (total fell), so "before" joins two clean spans.
before = [a + b for a, b in zip(window("20260410", "20260802"), window("20260814", "20260917"))]
after = window("20261001", "20261130")
before_to_aug = window("20260410", "20260802")  # robustness: end the before window well ahead of September
B, A = summary(before), summary(after)
diff = A["mean"] - B["mean"]; se = math.hypot(A["se"], B["se"])
out = {"before_to_aug": summary(before_to_aug), "before": dict(B, span="10 Apr to 2 Aug and 14 Aug to 17 Sep 2026", days=114 + 34),
       "after": dict(A, span="1 Oct to 30 Nov 2026", days=60),
       "mean_diff": round(diff, 3), "mean_diff_ci95": [round(diff - 1.96 * se, 3), round(diff + 1.96 * se, 3)],
       "per_day_before": round(B["n"] / (114 + 34), 1), "per_day_after": round(A["n"] / 60, 1),
       "note": "Exact per-star counts from archived US App Store pages. Ratings Apple removes between snapshots lower the net count."}
json.dump(out, open("data/star_windows_us.json", "w"), indent=1)
print(json.dumps(out, indent=1))

# Windows between archive copies on a 14-day grid; copies less than 7 days apart are merged into the next window.
import datetime
rows = [r for r in json.load(open("data/star_counts_us.json")) if r["fmt"] == "exact"]
day = lambda r: datetime.date(int(r["ts"][:4]), int(r["ts"][4:6]), int(r["ts"][6:8]))
grid, t = [], datetime.date(2026, 4, 10)
while t <= datetime.date(2026, 11, 30):
    grid.append(t); t += datetime.timedelta(days=14)
grid.append(datetime.date(2026, 11, 30))
snap = []
for g in grid:
    best = min(rows, key=lambda r: abs((day(r) - g).days))
    if not snap or best is not snap[-1]:
        snap.append(best)
merged = [snap[0]]
for s in snap[1:]:
    if (day(s) - day(merged[-1])).days < 7 and s is not snap[-1]:
        continue
    merged.append(s)
weeks = []
for a, b in zip(merged, merged[1:]):
    d = [y - x for x, y in zip(a["counts_5_to_1"], b["counts_5_to_1"])]; n = sum(d)
    if n <= 0 or min(d) < -20:  # Apple's removal window in August
        continue
    weeks.append({"from": str(day(a)), "to": str(day(b)), "days": (day(b) - day(a)).days, "n": n,
                  "mean": round(sum(s * x for s, x in zip([5, 4, 3, 2, 1], d)) / n, 3), "one": round(d[4] / n, 4)})
json.dump(weeks, open("data/star_two_weeks_us.json", "w"), indent=1)
