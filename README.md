# Indian Stocks Analysis: swing momentum model

A model for holding NSE shares for a few months, tested on daily prices from January 2015 to November 2026, with company results from screener.in.

The goal was Pricol- or ACE-style compounding. The tested result is more modest: about 19% a year against about 11% for Nifty 50. Falls along the way were large.

## The rule (chosen version)

1. At each month-end, take NSE equity shares (no ETFs). Each must average at least ₹5 crore a day of turnover over 60 days, be priced at ₹20 or more, and have a year of price history.
2. Score each share by its 12-month rise, skipping the latest month, divided by its yearly volatility.
3. If Nifty 50 closes below its 200-day average, sell everything and hold cash.
4. Otherwise hold 20 shares in equal amounts. Keep a share while it ranks in the top 40, and fill empty places with the best-ranked shares you don't already hold.
5. Trade on the first trading day after month-end. The average holding time is about 3.3 months.

## Results (0.6% round-trip cost on every trade)

| Version | Shares | A year 2016–26 | Worst fall | 2016–20 | 2021–26 |
|---|---|---|---|---|---|
| **Momentum, top 20, keep while top 40 (chosen)** | NSE ₹5 Cr+/day | **19.2%** | −32% | 12.9% | 24.7% |
| Momentum, top 20, sell when out of top 20 | NSE ₹5 Cr+/day | 16.1% | −36% | 9.6% | 22.1% |
| Momentum + sales up 15%, profit > 0, debt/equity ≤ 1.5 | NSE ₹1 Cr+/day | 5.6% | −49% | −5.4% | 16.2% |
| Momentum + strict 3-year growth, ROCE ≥ 15, low debt | NSE ₹5 Cr+/day | 7.1% | −36% | | |
| Momentum, BSE-only shares (2% cost) | BSE ₹10 lakh+/day | 10.7% | −45% | 1.0% | 22.3% |
| Momentum + sales up 15%, profit, debt/equity ≤ 1.5, BSE-only (2% cost) | BSE ₹10 lakh+/day | −4.6% | −68% | −14.6% | 6.0% |
| All liquid NSE shares, equal weight | NSE ₹5 Cr+/day | 9.8% | −52% | | |
| Nifty 50 | index | 10.9% | −29% | 13.3% | 9.6% |

Calendar years for the chosen rule against Nifty 50:

| Year | Rule | Nifty |
|---|---|---|
| 2016 | -7% | +8% |
| 2017 | +93% | +29% |
| 2018 | -18% | +3% |
| 2019 | -4% | +12% |
| 2020 | +35% | +15% |
| 2021 | +95% | +24% |
| 2022 | -17% | +4% |
| 2023 | +51% | +20% |
| 2024 | +27% | +9% |
| 2025 | +14% | +11% |
| 2026 (to Oct) | -2% | -12% |

## What the tests say

- **Price strength is the tested edge.** The rule beat Nifty in both halves (2016–20 and 2021–26). Choosing a random half of each month's picks still made 12.4% a year or more in 95% of 200 runs (median 18.8%). Shares ranked 21–40 did worse than ranks 1–20, so the ranking itself carries information.
- **The gains come in bursts.** 2017, 2021 and 2023 made most of the money. Without the 5 best months, the yearly return falls to 11%, and without the 10 best to about 5.5%. Losing years were 2016 (−7%), 2018 (−18%), 2019 (−4%) and 2022 (−17%).
- **Costs matter.** At 1.2% round-trip cost the yearly return is 17.3%, and at 2% it is 14.9%.
- **"Good fundamentals" filters lowered returns.** Every filter on past results (3-year growth, ROCE, debt, even just "profit is positive") cut returns. On 2019–26 they did cut the worst fall to about 20%. Many big winners were turnarounds with weak past numbers. Pricol in 2020 is one example: it had losses in FY19 and FY20. Use the numbers as a safety check on single names, not as a return booster.
- **BSE-only shares did not add returns, with or without a fundamentals filter.** Results for 1,663 BSE-only companies were tested; adding the growth/profit/debt filter made returns negative (−4.6% a year, −68% worst fall). Only about 50 BSE-only shares trade ₹1 crore or more a day. Spreads are wide, and the momentum version on them had 45–52% falls.

## Avoiding hindsight

- Prices are split- and bonus-adjusted by chaining each day's close against NSE's adjusted previous close.
- Each month uses only shares that were listed and liquid then. Delisted shares stay in the data.
- A yearly result enters the test only about 95 days after the financial year ends. The legal deadline is 60 days.
- Screener shows restated history. Restatements are usually small, but the fundamentals tests carry this mild hindsight.
- 3-year growth figures exist only from mid-2018, because screener's history starts with FY2015.
- 176 ETFs were excluded by ISIN (INF…). 179 renamed companies were matched to their current symbol by ISIN.

## Today's shortlist

`results/shortlist.json` holds the top 40 by score at the 27 Nov 2026 close, with the latest yearly results. Before buying any name, check its business, its industry position and the management's guidance from the latest results call. Those checks are done by hand because they have no testable history.

## Files

- `scripts/pull.py`, `scripts/build.py`: download NSE daily bhavcopies (2015 onwards) and build the adjusted price panel.
- `scripts/prep.py`, `scripts/univ.py`: turn the panel into arrays and list the liquid universe.
- `scripts/fetch.py`, `fetch_lib.py`, `fixshort.py`, `fund.py`, `alias.py`, `nseisin.py`: download yearly results from screener.in, parse them, map renamed symbols and ETFs.
- `scripts/bt.py` … `bt7.py`, `buf.py`, `stress.py`: the backtests. `buf.py` is the chosen rule.
- `scripts/bsepull.py`, `bsebuild.py`, `bseuniv.py`, `bsebt.py`: the BSE-only test.
- `scripts/shortlist.py`, `export.py`: the current shortlist and the chart data.
- `data/nse_month_end.csv.gz`: month-end close, adjusted close and 60-day median turnover for every NSE share, 2015–26.
- `data/fundamentals/*.json`: yearly P&L, balance sheet and ratio tables from screener.in, one file per NSE symbol or BSE code.
- `data/EQUITY_L.csv`, `etf.csv`, `sym2isin.json`, `isin2sym.json`, `alias.json`, `univ.txt`, `bseuniv.txt`: index and mapping data.
- `results/`: the shortlist, growth curves, the test table and yearly returns.

The raw daily files (NSE about 330 MB, BSE about 740 MB) are not in the repo. `pull.py` and `bsepull.py` rebuild them. The scripts use `/tmp/claude-0/swing` as their working folder; change that path to run them somewhere else.

Not investment advice. A backtest shows what a rule would have done, not what it will do.

Nifty 50 daily closes (for the 200-day filter) are not included; the scripts read them from a local `nifty_daily.json` of [date, open, high, low, close, ...] rows.
