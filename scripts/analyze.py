"""Aggregate coded reviews into the numbers the page shows (data/findings.json). No review text is written."""
import collections, glob, json, math
R = {json.loads(l)["id"]: json.loads(l) for l in open(".cache/derived/reviews.jsonl")}
codes = {}
for fn in sorted(glob.glob(".cache/coding/out/batch_*.jsonl")):
    for l in open(fn):
        l = l.strip()
        if l:
            c = json.loads(l)
            codes[c["id"]] = c
MAINS = ["forced_pay", "ads", "billing", "price", "quality", "bugs", "other"]
coded = [dict(R[i], **{"main": c["main"], "flags": c.get("flags", [])}) for i, c in codes.items() if i in R]
bad = [c for c in coded if c["main"] not in MAINS]
assert not bad, f"unknown codes: {set(c['main'] for c in bad)}"

def month(r): return r["date"][:7]
months = sorted({month(r) for r in coded})
by_month = {m: collections.Counter(r["main"] for r in coded if month(r) == m) for m in months}
all_by_month = collections.Counter(month(r) for r in R.values() if r["date"] >= "2025-07-01")
one_star = collections.Counter(month(r) for r in R.values() if r["date"] >= "2025-07-01" and r["stars"] == 1)

# countries: first month with a forced_pay review, and Oct-Nov 2026 counts
fp = [r for r in coded if r["main"] == "forced_pay"]
first = {}
for r in sorted(fp, key=lambda r: r["date"]):
    first.setdefault(r["cc"], r["date"])
late = collections.Counter(r["cc"] for r in fp if r["date"] >= "2026-10-01")
early = collections.Counter(r["cc"] for r in fp if r["date"] < "2026-10-01")
crit_late = collections.Counter(r["cc"] for r in coded if r["date"] >= "2026-10-01")

# agreement with the independent coder on the validation sample
val = {}
try:
    for l in open(".cache/coding/out/validation_sonnet.jsonl"):
        c = json.loads(l); val[c["id"]] = c["main"]
except FileNotFoundError:
    pass
pairs = [(codes[i]["main"], m) for i, m in val.items() if i in codes]
agree = sum(a == b for a, b in pairs) / len(pairs) if pairs else None
kappa = None
if pairs:
    n = len(pairs); pa = agree
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in MAINS) / n / n
    kappa = (pa - pe) / (1 - pe)
def pr(code):
    tp = sum(a == code and b == code for a, b in pairs); fp_ = sum(a == code and b != code for a, b in pairs)
    fn = sum(a != code and b == code for a, b in pairs)
    return {"tp": tp, "fp": fp_, "fn": fn}

out = {
    "n_reviews_total": len(R), "n_storefronts": len({r["cc"] for r in R.values()}),
    "n_coded": len(coded), "coded_window": [min(r["date"] for r in coded), max(r["date"] for r in coded)],
    "months": months,
    "by_month": {m: {k: by_month[m][k] for k in MAINS} for m in months},
    "all_reviews_by_month": {m: all_by_month[m] for m in months},
    "one_star_by_month": {m: one_star[m] for m in months},
    "forced_pay_first_date_by_country": first,
    "forced_pay_since_oct_by_country": dict(late.most_common()),
    "forced_pay_before_oct_by_country": dict(early.most_common()),
    "critical_since_oct_by_country": dict(crit_late.most_common()),
    "validation": {"n": len(pairs), "agreement": agree, "kappa": kappa,
                   "forced_pay": pr("forced_pay") if pairs else None, "ads": pr("ads") if pairs else None},
    "flags": {f: sum(f in r["flags"] for r in coded) for f in ["ai_alt", "long_time_user", "account_required"]},
}
json.dump(out, open("data/findings.json", "w"), indent=1)
# Balanced panel: Apple's feed holds the 500 newest reviews per storefront, so busy countries reach back
# only a few months. Monthly shares use only storefronts whose window starts before the first month shown.
PANEL_START = "2025-07-01"
first_seen = collections.defaultdict(lambda: "9999")
for r in R.values():
    first_seen[r["cc"]] = min(first_seen[r["cc"]], r["date"])
panel = sorted(cc for cc in first_seen if first_seen[cc] <= PANEL_START)
pm = collections.defaultdict(collections.Counter)
for r in coded:
    if r["cc"] in panel and r["date"] >= PANEL_START:
        pm[month(r)][r["main"]] += 1
out["panel"] = {"start": PANEL_START, "storefronts": len(panel), "excluded": sorted(set(first_seen) - set(panel)),
                "by_month": {m: {k: pm[m][k] for k in MAINS} for m in sorted(pm)}}
json.dump(out, open("data/findings.json", "w"), indent=1)
for m in months:
    t = sum(by_month[m].values())
    print(m, f"{t:4d}", " ".join(f"{k[:6]} {100*by_month[m][k]/t:4.1f}%" for k in MAINS[:4]))
print("validation", out["validation"])
print("forced_pay since Oct by country", out["forced_pay_since_oct_by_country"])
