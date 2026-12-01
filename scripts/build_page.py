"""Fill page/index.template.html with numbers computed from data/*.json and write public/index.html.
Every number on the page comes from here; tests/test_page_numbers.py checks them again."""
import collections, datetime, glob, json, re
F = json.load(open("data/findings.json"))
S = json.load(open("data/star_windows_us.json"))
X = json.load(open("data/extra_facts.json"))
M = json.load(open("data/manual_checks.json"))
P = json.load(open("data/benchmark_picsart_us.json"))
T = json.load(open("data/star_two_weeks_us.json"))
pm = F["panel"]["by_month"]
def share(ms, code):
    n = sum(sum(pm[m].values()) for m in ms); k = sum(pm[m][code] for m in ms)
    return k, n, round(100 * k / n, 1)
BEFORE, AFTER = ["2026-06", "2026-07", "2026-08"], ["2026-10", "2026-11"]
BASE = [m for m in pm if m < "2026-05"]
fpb, fpa, fp0 = share(BEFORE, "forced_pay"), share(AFTER, "forced_pay"), share(BASE, "forced_pay")
bb, ba = share(BEFORE, "billing"), share(AFTER, "billing")
v = F["validation"]
facts = {
    "as_of": "1 December 2026",
    "fp_before_pct": fpb[2], "fp_after_pct": fpa[2], "fp_base_pct": fp0[2],
    "billing_before": bb[2], "billing_after": ba[2],
    "before_n": f'{S["before"]["n"]:,}', "after_n": f'{S["after"]["n"]:,}',
    "before_mean": f'{S["before"]["mean"]:.2f}', "after_mean": f'{S["after"]["mean"]:.2f}',
    "before_one": round(100 * S["before"]["shares_5_to_1"][4], 1), "after_one": round(100 * S["after"]["shares_5_to_1"][4], 1),
    "before_span": "10 April to 17 September 2026", "after_span": "1 October to 30 November 2026",
    "diff": f'{S["mean_diff"]:+.2f}', "diff_ci": f'{S["mean_diff_ci95"][0]:+.2f} to {S["mean_diff_ci95"][1]:+.2f}',
    "per_day_before": round(S["per_day_before"]), "per_day_after": round(S["per_day_after"]),
    "n_reviews": f'{F["n_reviews_total"]:,}', "n_storefronts": F["n_storefronts"], "n_coded": f'{F["n_coded"]:,}',
    "panel_storefronts": F["panel"]["storefronts"],
    "us_before": X["us_before"], "us_after": X["us_after"], "us_written_one": X["us_written_one"],
    "in_before": X["in_before"], "in_after": X["in_after"],
    "ai_alt": F["flags"]["ai_alt"], "close_n": M["close_screen"]["verified"], "close_hits": M["close_screen"]["keyword_hits"], "fp_since_sep": X["fp_since_sep"],
    "agree": round(100 * v["agreement"]), "kappa": f'{v["kappa"]:.2f}',
    "val_fp_tp": v["forced_pay"]["tp"], "val_fp_split": v["forced_pay"]["fp"] + v["forced_pay"]["fn"],
    "n_snapshots": X["n_snapshots"],
}
facts.update({"pic_before_mean": f'{P["before"]["mean"]:.2f}', "pic_after_mean": f'{P["after"]["mean"]:.2f}',
              "pic_before_n": f'{P["before"]["n"]:,}', "pic_after_n": f'{P["after"]["n"]:,}',
              "pic_before_apr": f'{P["before_to_apr28"]["mean"]:.2f} on {P["before_to_apr28"]["n"]:,} ratings'})
facts["quality_june"] = share(["2026-06"], "quality")[2]
facts["us_window_start"] = datetime.date.fromisoformat(X["us_window_start"]).strftime("%-d %B %Y")
big = [w for w in T if w["n"] >= 900]
pre = [w["mean"] for w in big if w["to"] <= "2026-09-17"]; post = [w["mean"] for w in big if w["from"] >= "2026-09-25"]
facts.update({"pre_range": f"{min(pre):.2f} to {max(pre):.2f}", "post_range": f"{min(post):.2f} to {max(post):.2f}",
              "before_aug_mean": f'{S["before_to_aug"]["mean"]:.2f}'})
def d2(s): return datetime.date.fromisoformat(s).strftime("%-d %b")
facts["table_weeks"] = ("<table><thead><tr><th>Window</th><th class='n'>New ratings</th><th class='n'>Mean</th><th class='n'>One star</th></tr></thead><tbody>" +
    "".join(f"<tr><td>{d2(w['from'])} to {d2(w['to'])}</td><td class='n'>{w['n']:,}</td><td class='n'>{w['mean']:.2f}</td><td class='n'>{100*w['one']:.1f}%</td></tr>" for w in T) + "</tbody></table>")
facts["og_description"] = (f"Complaints about forced payment rose from {fp0[2]}% of critical reviews (July 2025 to April 2026) to {fpa[2]}% in October and November 2026. "
                           f"New US ratings: mean {facts['before_mean']} before, {facts['after_mean']} after.")

LABELS = {"forced_pay": "Forced payment", "ads": "Ads", "quality": "Image quality", "billing": "Billing", "price": "Price", "bugs": "Bugs", "other": "Other"}
months = sorted(pm)
def mlabel(m): return ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][int(m[5:]) - 1] + " " + m[2:4]
rows = "".join(
    f"<tr><td>{mlabel(m)}</td><td class='n'>{sum(pm[m].values())}</td>" +
    "".join(f"<td class='n'>{round(100 * pm[m][k] / sum(pm[m].values()), 1)}%</td>" for k in ["forced_pay", "ads", "quality", "billing"]) + "</tr>"
    for m in months)
facts["table_mix"] = ("<table><thead><tr><th>Month</th><th class='n'>Reviews</th><th class='n'>Forced payment</th><th class='n'>Ads</th>"
                      "<th class='n'>Image quality</th><th class='n'>Billing</th></tr></thead><tbody>" + rows + "</tbody></table>")
import datetime
def day(d): return datetime.date.fromisoformat(d).strftime("%-d %b %Y")
crow = "".join(f"<tr><td>{c['name']}</td><td class='n'>{day(c['window_start'])}</td><td class='n'>{c['before']}</td><td class='n'>{c['after']}</td></tr>" for c in X["countries"])
facts["table_countries"] = ("<table><thead><tr><th>Storefront</th><th class='n'>Oldest review in feed</th><th class='n'>Forced payment, Jun to Aug</th>"
                            "<th class='n'>Forced payment, Oct and Nov</th></tr></thead><tbody>" + crow + "</tbody></table>")

html = open("page/index.template.html").read()
def fill(m):
    k = m.group(1)
    if k not in facts: raise KeyError(f"no fact for {{{{{k}}}}}")
    return str(facts[k])
html = re.sub(r"\{\{(\w+)\}\}", fill, html)
open("public/index.html", "w").write(html)
chart = {"months": [mlabel(m) for m in months],
         "series": {k: [round(pm[m][k] / sum(pm[m].values()), 4) for m in months] for k in ["forced_pay", "ads", "quality"]},
         "n": [sum(pm[m].values()) for m in months],
         "stars": {"before": S["before"]["shares_5_to_1"], "after": S["after"]["shares_5_to_1"]}}
json.dump(chart, open("public/data.json", "w"))
json.dump(facts | {"table_mix": None, "table_countries": None}, open("data/page_facts.json", "w"), indent=1)
print("built public/index.html with", len(facts), "facts")
