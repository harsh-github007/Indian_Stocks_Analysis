# NSE Momentum

**Does buying India’s strongest shares beat the Nifty 50? A 129-month backtest on corrected exchange prices.**

[![Project checks](https://github.com/harsh-github007/Indian_Stocks_Analysis/actions/workflows/checks.yml/badge.svg)](https://github.com/harsh-github007/Indian_Stocks_Analysis/actions/workflows/checks.yml)

[Live dashboard](https://nse-momentum-hr.vercel.app/) · [Harsh Raj](https://www.harsh-raj.com/)

Each month, the model ranks the actively traded shares on the National Stock Exchange of India (NSE). It holds the 20 with the strongest past return for their volatility. It moves to cash when the Nifty 50 index is below its 200-session average. The backtest runs from February 2016 to October 2026 and deducts trading costs.

[![Growth of ₹1 lakh in the momentum portfolio and the Nifty 50, with the 11 best months marked in yellow](docs/performance.png)](https://nse-momentum-hr.vercel.app/)

## Results

| | Momentum | Nifty 50 |
| --- | ---: | ---: |
| Growth a year | **26.39%** | 10.92% |
| Final value of ₹1 lakh | ₹12,40,200 | ₹3,04,790 |
| Largest monthly drawdown | 26.35% | 29.34% |
| Annualized volatility | 20.41% | 16.28% |
| Sharpe ratio at a zero cash rate | 1.26 | 0.72 |
| Growth a year, Feb 2016 to Dec 2020 | 17.46% | 13.31% |
| Growth a year, Jan 2021 to Oct 2026 | 34.45% | 8.95% |

The model held shares in 95 months and cash in 34. Returns exclude ordinary dividends on both sides. The repository contains the [monthly values](results/curves.json) and the [calendar years](results/years.json).

## How much of the lead comes from a few months?

**Without the 11 best of the 129 months, the lead is gone.** Growth falls from 26.39% to 10.73% a year, and the index grew 10.92%. The [dashboard](https://nse-momentum-hr.vercel.app/#stress) takes the months out one at a time.

| Check | Result |
| --- | --- |
| Growth with the ten best months set to zero | 11.87% a year |
| Growth with the 11 best months set to zero | 10.73% a year |
| Overlapping 12-month windows ahead of the index | 82 of 118 |
| Calendar years behind the index | 2016, 2018, 2019 and 2022 |
| Monthly alpha after index exposure | 1.78%, with a 95% interval of 0.56% to 3.00% |
| Annual lead across 2,000 resampled histories | 95% range of −0.07 to +35.29 percentage points |

The last range includes zero, so the backtest does not prove a lasting lead.

<details>
<summary>How these checks work</summary>

- **Stress test.** The largest monthly returns become zero. The index and the number of months stay the same. The test selects the months in hindsight.
- **Windows.** Adjacent 12-month windows share 11 months, so the observations are dependent.
- **Regression.** The model regresses monthly strategy returns on index returns at a zero cash rate. Beta is 0.368 and R² is 8.64%. The interval uses Newey–West standard errors with three lags. It also excludes zero with zero, six and twelve lags. The regression does not adjust for size or value.
- **Bootstrap.** Each sample draws paired monthly returns in six-month blocks. With three-month blocks, the range is +0.08 to +33.43 and excludes zero. The method cannot remove the effect of choosing this strategy among several.
- **Tail losses.** The worst 5% of months contain seven observations. The smallest loss in the group is 9.34% (value at risk). The mean loss is 11.43% (expected shortfall).

```text
Growth a year = (final value / initial value) ^ (12 / months) − 1
Drawdown      = current value / highest value to date − 1
```

</details>

## Price correction

The first version of this study returned 19.19% a year. Its prices contained four errors. Each row adds one correction to the rows above it.

| Correction | Growth a year | What was wrong |
| --- | ---: | --- |
| Original prices | 19.19% | The NSE daily files without any adjustment. |
| 1. Splits and bonus issues | 25.38% | A 1-for-10 split appeared as a 90% loss. The fix applies 834 ratios from [NSE notices](data/splits_bonuses.csv). |
| 2. Renamed shares | 26.31% | A new symbol removed a share from the ranking for about a year. The fix joins 256 [symbol changes](data/renames.csv). |
| 3. Weekend sessions | 27.23% | The download skipped twelve [weekend sessions](data/weekend_sessions.csv), such as Diwali trading. The next session’s file gives each missing close. |
| 4. Demergers and similar events | **26.39%** | The value that left a share appeared as a loss. The return on [89 ex-dates](data/other_events.csv) now starts from the opening price. |

The fourth correction lowers the result, and the study keeps it. Two checks support the final figure.

- A second implementation, written from the rules below, selects the same shares in all 129 months. Its monthly returns agree within 0.01 percentage points.
- BSE prices are available for 1,787 of the 1,900 monthly positions. With those prices, the model returns 26.36%.

<details>
<summary>Results by period, examples and remaining gaps</summary>

| Correction | Feb 2016 to Dec 2020 | Jan 2021 to Oct 2026 | Largest monthly drawdown | Ten best months set to zero |
| --- | ---: | ---: | ---: | ---: |
| Original prices | 14.13% | 23.63% | 31.75% | 5.55% |
| 1. Splits and bonus issues | 15.29% | 34.57% | 26.75% | 10.65% |
| 2. Renamed shares | 16.16% | 35.55% | 25.92% | 11.48% |
| 3. Weekend sessions | 18.55% | 35.03% | 25.62% | 12.46% |
| 4. Demergers and similar events | 17.46% | 34.45% | 26.35% | 11.87% |

**Examples.** Bajaj Finance fell from ₹11,393.30 to ₹1,162.80 on 8 September 2016 because of a split and a bonus issue. STAR fell 54% on 6 December 2024 because of a demerger. The model held Bajaj Finance at the time.

**Month end.** October 2016 now ends with the Diwali session on Sunday 30 October, so one Nifty value changes. The [original results](results/original/) remain in the repository.

**Shares that stopped trading.** The model values these shares at their last price. In the original results, this affected 12 of 1,900 monthly positions. Eight shares changed symbol and four merged into another company. None was an insolvency. Three positions remain after the symbol changes are joined. The table applies a loss to every affected position as a [stress case](scripts/delisting.py).

| Loss applied | Original prices | Corrected prices |
| ---: | ---: | ---: |
| None | 19.19% | 26.39% |
| 20% | 17.87% | 26.04% |
| 50% | 15.88% | 25.52% |
| 100% | 12.55% | 24.63% |

**Remaining gaps.** The 89 events cover NSE shares with a median daily turnover above ₹1 crore. They include every opening fall beyond the 20% daily price limit, but smaller events can be missing. The BSE files also ignore splits, and no correction exists for them.

</details>

## How the model works

1. **Choose the shares.** Use NSE shares and exclude exchange-traded funds. Each share needs a price of at least ₹20, a median daily turnover of at least ₹5 crore over 60 sessions and 240 prices in the last 252 sessions.
2. **Score them.** Divide the return from 252 sessions ago to 21 sessions ago by annualized volatility. The latest month does not count.
3. **Build the portfolio.** Hold 20 equal positions. Keep a share while it ranks in the top 40. Fill vacancies in rank order.
4. **Check the trend.** Hold cash when the Nifty 50 ends the month below its 200-session average. Cash earns nothing.
5. **Trade.** Use the closing price of the next session. Deduct 0.6% for a full round trip.

The rules are in [`scripts/buf.py`](scripts/buf.py). About a fifth of the portfolio changes in an average month.

<details>
<summary>Other versions tested</summary>

| Strategy | Growth a year | Largest drawdown |
| --- | ---: | ---: |
| **Momentum, keep a share while it ranks in the top 40** | **26.4%** | **26%** |
| Momentum, sell below rank 20 | 27.9% | 28% |
| Momentum with sales growth, profit and limited debt | 13.2% | 41% |
| Momentum with three-year growth and return on capital | 11.1% | 36% |
| Momentum in BSE-only shares, uncorrected prices | 10.7% | 45% |
| All liquid NSE shares, equal weight | 14.4% | 50% |
| Nifty 50 | 10.9% | 29% |

The top-40 rule was chosen on the original prices. With corrected prices, selling below rank 20 returns more. The study keeps the first choice, because a change after the result would add hindsight.

The third version needs sales growth of at least 15%, a positive profit and a debt-to-equity ratio of 1.5 or less. It accepts shares with a turnover of ₹1 crore. The equal-weight portfolio has no trend filter or trading cost.

The [saved comparison](results/tests.json) selects periods by signal date. Its first period has 60 months and ends in January 2021, so its 17.1% differs from the 17.46% above.

</details>

## Dashboard

The [live dashboard](https://nse-momentum-hr.vercel.app/) runs in the browser on saved results. It has no live prices.

| View | Question |
| --- | --- |
| [Result](https://nse-momentum-hr.vercel.app/#performance) | How did ₹1 lakh grow, and what did each month return? |
| [Result without the best months](https://nse-momentum-hr.vercel.app/#stress) | How much of the lead rests on a few months? |
| [Risk](https://nse-momentum-hr.vercel.app/#risk) | When did it trail the index, and how certain is the lead? |
| [Rankings](https://nse-momentum-hr.vercel.app/#ranks) | Which 40 shares ranked highest on 27 November 2026? |
| [Basket](https://nse-momentum-hr.vercel.app/#basket) | Which share adds the most risk to a basket? |
| [Method](https://nse-momentum-hr.vercel.app/#method) | How is each figure calculated? |

Yellow marks what each result leans on most, and red marks losses. Each view except **Method** exports a CSV file. The files use decimal returns, so `0.05` means 5%.

![Basket of five equal weights with different contributions to portfolio variance](docs/basket.png)

<details>
<summary>Basket example and portfolio weights</summary>

The basket starts with the five highest-ranked shares at 20% each. STLTECH contributes 27.94% of the portfolio variance, and SBC contributes 7.78%. The example uses 252 sessions through 27 November 2026.

The next test sets the weights on the first 168 sessions and measures annualized volatility on the last 84.

| Weights | First 168 sessions | Last 84 sessions |
| --- | ---: | ---: |
| Equal | 32.63% | 27.81% |
| Inverse volatility | 28.49% | 25.72% |
| Minimum variance | 28.69% | 25.59% |

The shares were selected at the end of the sample, so the test contains hindsight. It excludes costs and taxes. A missing or invalid price removes both adjacent returns from the whole basket.

```text
Minimize     wᵀ Σ* w
Subject to   Σ wᵢ = 1     and     0 ≤ wᵢ ≤ max(0.35, 1/N)
Σ* = (1 − λ) Σ + λ diag(Σ),   λ = 25% at the start
Effective holdings = 1 / Σ wᵢ²
```

[`analysis.mjs`](dashboard/analysis.mjs) solves this with projected gradient descent. It also contains the regression, the bootstrap and the tail-loss estimates.

</details>

## Run it yourself

**Dashboard.** Python 3.8 or later.

```sh
python3 -m http.server 8182 --bind 127.0.0.1 --directory dashboard
```

Open [127.0.0.1:8182](http://127.0.0.1:8182/). Press **Ctrl+C** to stop the server.

**Tests.** Node.js 20 or later.

```sh
node --test test.mjs
```

**Backtest.** Python 3.10 or later, NumPy and a daily Nifty 50 file. The repository contains every other input.

```sh
export NIFTY_DAILY=/path/to/nifty_daily.json
python3 scripts/from_dataset.py --fix-splits --join-renames --add-weekends --fix-demergers
python3 scripts/bt3.py
python3 scripts/export.py
```

The [script guide](scripts/README.md) gives the file format, the remaining steps and the known data problems.

## Repository

| Path | Contents |
| --- | --- |
| [`dashboard/`](dashboard/) | The live site in HTML, CSS and JavaScript. It needs no build step. The typeface is [Anek Latin](https://github.com/EkType/Anek) by Ek Type, under the [SIL Open Font License](dashboard/fonts/OFL.txt). |
| [`scripts/`](scripts/README.md) | Downloads, price corrections, backtest and statistics in Python. |
| [`results/`](results/) | Saved output. [`results/original/`](results/original/) holds the uncorrected version. |
| [`data/`](data/) | Corporate notices, symbol changes and company results. |
| [`dataset/`](dataset/README.md) | 5.5 million NSE and 10.2 million BSE daily prices since January 2015, and yearly results for 3,810 companies. |

`results/` also contains two earlier pattern studies. Read the [known problems](scripts/README.md#known-data-problems) before you use them.

## Limits

- The momentum rule was chosen among several versions, so the result contains hindsight.
- The model ignores taxes and the effect of large orders on prices.
- Drawdowns use month-end values. Losses within a month can be deeper.
- Company results can include later revisions. This affects the versions with company filters.
- Past results do not predict future returns. This project is research, not investment advice.

The data come from NSE and BSE daily files, NSE corporate notices and screener.in company pages.
