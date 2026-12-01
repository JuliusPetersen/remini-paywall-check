"""Every number marked with data-fact on the page must equal the value computed from the data files."""
import json, pathlib, re, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]

class PageNumbers(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "public/index.html").read_text()
        self.facts = json.loads((ROOT / "data/page_facts.json").read_text())

    def test_no_unfilled_placeholders(self):
        self.assertNotIn("{{", self.html)

    def test_data_facts_match(self):
        spans = re.findall(r'data-fact="(\w+)">([^<]+)<', self.html)
        self.assertGreater(len(spans), 15)
        for key, shown in spans:
            key = key.removesuffix("_b")
            with self.subTest(key=key):
                self.assertEqual(shown.strip(), str(self.facts[key]))

    def test_star_windows_add_up(self):
        s = json.loads((ROOT / "data/star_windows_us.json").read_text())
        for w in ("before", "after"):
            self.assertEqual(sum(s[w]["counts_5_to_1"]), s[w]["n"])
            self.assertAlmostEqual(sum(s[w]["shares_5_to_1"]), 1, places=3)
            self.assertTrue(all(c >= 0 for c in s[w]["counts_5_to_1"]))

    def test_headline_shares_recompute(self):
        f = json.loads((ROOT / "data/findings.json").read_text())
        pm = f["panel"]["by_month"]
        k = sum(pm[m]["forced_pay"] for m in ("2026-10", "2026-11"))
        n = sum(sum(pm[m].values()) for m in ("2026-10", "2026-11"))
        self.assertEqual(round(100 * k / n, 1), self.facts["fp_after_pct"])

    def test_no_review_text_published(self):
        # the public folder holds aggregates only
        for p in (ROOT / "public").rglob("*.json"):
            self.assertNotIn('"text"', p.read_text())

if __name__ == "__main__":
    unittest.main()
