# Remini's paywall shows up in reviews, not in stars

Live page: https://remini-paywall-check.bot-pulse.workers.dev

In autumn 2026 Remini, the photo app owned by Bending Spoons, appears to have replaced its ad-supported free path with a hard paywall in many countries. This project measures what changed on the App Store from public data and turns the gap in the published paywall evidence into a test design.

## What it found (data as of 1 December 2026)

- Among one to three star reviews in 130 storefronts, complaints about forced payment rose from 1.9% (June to August 2026) to 23.2% (October and November). In the US they went from 3 of 89 to 19 of 60.
- The star mix of new US ratings did not move: mean 4.40 for 19,401 ratings before the change and 4.39 for 6,304 after (difference -0.01, 95% interval -0.04 to +0.03).
- Only 68 of 4,326 critical reviews name ChatGPT, Gemini or another app as the alternative.
- Remini's help article still tells users they can revert to the free version after a trial.

Published evidence (RevenueCat 2026, Cao, Chintagunta and Li 2022) says hard paywalls earn more per install, but it comes from comparisons that leave out ad revenue. The page has a break-even calculator for that ad revenue and the test I would run.

## How the idea changed

My first idea was about Mailchimp, which Bending Spoons agreed to buy in November 2026. HTTP Archive data seemed to show its web footprint shrinking faster after its 2026 free-plan cut. A control check showed the crawl sample itself had shifted in 2026 (WordPress share down 13% a year, Shopify up 25%), so the decline could not be attributed. I dropped it and looked for a change where the data could carry the claim.

Within this project, a first monthly count mixed countries. Apple's feed keeps only the 500 newest reviews per storefront, so busy countries reach back weeks while small ones reach back years. The chart now uses only storefronts whose window covers the whole period.

## Method

1. `scripts/fetch_reviews.py` reads Apple's public RSS review feed, up to 500 reviews per storefront, with retries because the feed sometimes answers an empty page.
2. A first model (Claude Haiku) coded every one to three star review since July 2025 against `scripts/codebook.md`. A second model (Claude Sonnet) coded a random 300 on its own. Agreement 92%, Cohen's kappa 0.90.
3. `scripts/fetch_snapshots.py` and `scripts/rating_flow.py` read archived copies of the US App Store page. Since spring 2026 the page holds exact counts per star, so the difference between two copies is the set of ratings added in between.
4. `scripts/analyze.py`, `scripts/extra_facts.py` and `scripts/star_windows.py` aggregate. `scripts/build_page.py` fills every number on the page from the data files.

Review text stays in the local cache and is not published. The repository holds aggregates only.

## Not validated yet

- Who sees the paywall. Timing comes from reviews, not from Remini's configuration.
- Ad revenue per free user. No public source has it.
- Android. No public review feed used.
- No talks with Remini users or the team yet. Next step: five short interviews with users who left after the change.

## Run and test

```
python3 scripts/parse_reviews.py && python3 scripts/analyze.py && python3 scripts/extra_facts.py
python3 scripts/star_windows.py && python3 scripts/build_page.py
python3 -m unittest discover -s tests -p "test_*.py"
node --test tests/
```

The fetch scripts need network access and write to `.cache/` (ignored by git).

## Sources

See [sources.md](sources.md). The search for existing work is summarised on the page under "What exists already".

Built with Claude Code by [Julius Petersen](https://www.linkedin.com/in/julius-petersen-is), MSc student at Nova SBE, Lisbon. Independent work, not affiliated with or endorsed by Bending Spoons or Remini.
