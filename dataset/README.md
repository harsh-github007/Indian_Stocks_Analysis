# Indian shares dataset, Jan 2015 to 27 Nov 2026

Built from the NSE and BSE daily bhavcopy files and screener.in company pages. It covers 2,938 trading days from 1 Jan 2015 to 27 Nov 2026. Twelve weekend sessions are missing (see [`data/weekend_sessions.csv`](../data/weekend_sessions.csv)).

| File | What it holds |
|---|---|
| `nse_daily/YYYY.csv.gz` | Every NSE share in the EQ and BE series, each day: previous close, open, high, low, close, traded value (₹), and `adj_close` |
| `bse_daily/YYYY.csv.gz` | Every BSE share (group A/B/T/X…), each day: ISIN, name, group, previous close, open, close, traded value (₹), `adj_close`, and `bse_only` (1 if not trading on NSE that day) |
| `annual_results.csv` | Yearly results for about 4,000 companies (NSE symbol, or BSE code for BSE-only): sales, net profit, EPS, operating margin, ROCE, equity, borrowings. `public_from_est` is the earliest date a backtest should use the figure (about 95 days after year end) |
| `quarterly_results.csv` | The last 13 quarters for each company: sales, operating profit, margin, net profit, EPS |
| `cashflow_annual.csv` | Yearly cash flows: operating (CFO), investing, financing, net, free cash flow, and CFO as % of EBITDA |
| `shareholding_quarterly.csv` | Last ~12 quarters of promoter, FII, DII, government and public holding %, and number of shareholders |
| `companies.csv` | NSE symbols with ISINs, current symbol after renames, ETF flag, first and last trading date, and whether results exist |

Notes:

- **`adj_close` does not correct for splits and bonus issues.** It chains each day's close against the exchange's previous close, which the exchange files leave unadjusted on almost every ex-date. It also ignores demergers. Build corrected NSE prices with [`scripts/from_dataset.py`](../scripts/README.md#reproduce-the-momentum-result). Use `close` for the price actually traded.
- Results are in ₹ crore, as screener.in shows them. Consolidated figures are used where available with long enough history, otherwise standalone (see the `basis` column).
- Delisted shares stay in the price files up to their last trading day.
- `scripts/dataset.py` rebuilds these files from the raw downloads (`scripts/pull.py`, `scripts/bsepull.py`, `scripts/fetch.py`).
