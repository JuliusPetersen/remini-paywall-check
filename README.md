# Complaints about Remini's paywall nearly tripled while new US ratings stayed at 4.4

Live page: https://remini-paywall-check.bot-pulse.workers.dev

In autumn 2026 Remini, the photo app owned by Bending Spoons, appears to have replaced its ad-supported free path with a hard paywall in many countries. This project measures what changed on the App Store from public data and turns the gap in the published paywall evidence into a test design.

## What it found (data as of 1 December 2026)

- In the 130 storefronts whose review feed covers a full year, complaints about forced payment made up 7.9% of one to three star reviews from July 2025 to April 2026 and 23.2% in October and November 2026. The summer of 2026 was lower (1.9%) because image-quality complaints took over, so it is not used as the baseline.
- In the US, forced payment went from 3 of 89 critical reviews (June to August, the feed starts on 20 June) to 19 of 60 (October and November).
- New US ratings barely moved: mean 4.40 for 19,401 ratings before and 4.39 for 6,304 after, net per-star counts from archived store pages. Means in the windows between archive copies, mostly two to three weeks long, ranged from 4.32 to 4.44 before and 4.36 to 4.42 after.
- Same pattern at Picsart after its 4 May 2026 paywall change: new US ratings 4.21 before and 4.19 after, while written reviews of that version averaged 2.52 in a market-intelligence note.
- 19 of 178 forced-payment reviews since 15 September say the subscription screen cannot be closed or skipped (all 22 keyword hits read one by one). Remini's help article still tells users they can revert to the free version.

Published evidence (RevenueCat 2026, Cao, Chintagunta and Li 2022) says hard paywalls earn more per install, but it leaves out ad revenue. The page has a break-even calculator for that ad revenue and a two-layer test with a keep-or-roll-back rule.

## How the idea changed

My first idea was about Mailchimp, which Bending Spoons agreed to buy in November 2026. HTTP Archive data seemed to show its web footprint shrinking faster after its 2026 free-plan cut. A control check showed the crawl sample itself had shifted in 2026 (WordPress share down 13% a year, Shopify up 25%), so the decline could not be attributed. I dropped it and looked for a change where the data could carry the claim.

Within this project, a first monthly count mixed countries. Apple's feed keeps only the 500 newest reviews per storefront, so busy countries reach back weeks while small ones reach back years. The chart now uses only storefronts whose window covers the whole period. An independent review pass (a separate Claude session that saw only the finished outputs) then caught that I had compared against the summer, the lowest three months, so the headline now uses July 2025 to April 2026 as the baseline.

## Method

1. `scripts/fetch_reviews.py` reads Apple's public RSS review feed, up to 500 reviews per storefront, with retries because the feed sometimes answers an empty page.
2. A first model (Claude Haiku) coded every one to three star review since July 2025 against `scripts/codebook.md`. A second model (Claude Sonnet) coded a random 300 on its own. Agreement 92%, Cohen's kappa 0.90.
3. `scripts/fetch_snapshots.py` and `scripts/rating_flow.py` read archived copies of the US App Store page. Since spring 2026 the page holds exact counts per star, so the difference between two copies is the net change, ratings added minus ratings Apple removed.
4. `scripts/analyze.py`, `scripts/extra_facts.py`, `scripts/star_windows.py` and `scripts/benchmark_picsart.py` aggregate. `scripts/fetch_snapshots.py us <app-path> <from> <to> <step>` works for any app. `scripts/build_page.py` fills every number on the page from the data files.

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
