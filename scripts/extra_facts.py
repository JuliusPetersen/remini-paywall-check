"""Facts that need review-level data (kept in .cache): per-country counts, US written reviews, close mentions."""
import collections, glob, json, re
R = {json.loads(l)["id"]: json.loads(l) for l in open(".cache/derived/reviews.jsonl")}
C = {}
for f in glob.glob(".cache/coding/out/batch_*.jsonl"):
    for l in open(f):
        if l.strip():
            c = json.loads(l); C[c["id"]] = c
first = collections.defaultdict(lambda: "9999")
for r in R.values():
    first[r["cc"]] = min(first[r["cc"]], r["date"])
NAMES = {"us": "United States", "br": "Brazil", "tr": "Türkiye", "id": "Indonesia", "it": "Italy", "jp": "Japan", "th": "Thailand",
         "ph": "Philippines", "ar": "Argentina", "vn": "Vietnam", "ru": "Russia", "in": "India", "gb": "United Kingdom", "fr": "France",
         "mx": "Mexico", "es": "Spain", "de": "Germany", "co": "Colombia", "ua": "Ukraine", "ng": "Nigeria", "my": "Malaysia"}
def counts(cc, lo, hi):
    k = n = 0
    for i, c in C.items():
        r = R.get(i)
        if r and r["cc"] == cc and lo <= r["date"] < hi:
            n += 1; k += c["main"] == "forced_pay"
    return k, n
late = collections.Counter(R[i]["cc"] for i, c in C.items() if i in R and c["main"] == "forced_pay" and R[i]["date"] >= "2026-10-01")
countries = []
for cc, k in late.most_common():
    if k < 3: break
    b = counts(cc, "2026-06-01", "2026-09-01"); a = counts(cc, "2026-10-01", "2026-12-01")
    countries.append({"cc": cc, "name": NAMES.get(cc, cc.upper()), "window_start": first[cc],
                      "before": f"{b[0]} of {b[1]}" if b[1] else "–",
                      "after": f"{a[0]} of {a[1]}"})
us_b, us_a = counts("us", "2026-06-01", "2026-09-01"), counts("us", "2026-10-01", "2026-12-01")
in_b, in_a = counts("in", "2026-06-01", "2026-09-01"), counts("in", "2026-10-01", "2026-12-01")
us_written = [r for r in R.values() if r["cc"] == "us" and r["date"] >= "2026-10-01"]
CLOSE = re.compile(r"close|clos|skip|\bx\b|cerrar|fechar|sair|chiud|uscire|fermer|kapat|閉じ|닫|关闭|tutup|đóng|ปิด|закры|exit", re.I)
fp_sep = [R[i] for i, c in C.items() if i in R and c["main"] == "forced_pay" and R[i]["date"] >= "2026-09-15"]
out = {"countries": countries,
       "us_before": f"{us_b[0]} of {us_b[1]}", "us_after": f"{us_a[0]} of {us_a[1]}",
       "in_before": f"{in_b[0]} of {in_b[1]}", "in_after": f"{in_a[0]} of {in_a[1]}", "us_window_start": first["us"],
       "us_written_one": round(100 * sum(r["stars"] == 1 for r in us_written) / len(us_written)),
       "close_n": sum(bool(CLOSE.search(r["title"] + " " + r["text"])) for r in fp_sep), "fp_since_sep": len(fp_sep),
       "n_snapshots": len(json.load(open("data/star_counts_us.json")))}
json.dump(out, open("data/extra_facts.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != "countries"}), len(countries), "countries")
