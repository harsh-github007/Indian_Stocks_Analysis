# Indian Stocks Analysis — NSE momentum

The dashboard compares three portfolios with the Nifty 50 index. The study contains 129 monthly returns from February 2016 through October 2026. The stock rankings use a separate snapshot from 27 November 2026.

![Performance chart for the momentum portfolio and the Nifty 50 index](docs/performance.png)

## Quick start

1. Install Python 3.8 or a later version.
2. Open a terminal in the root directory of the repository.
3. Use this command to start the server.

```sh
python3 -m http.server 8182 --bind 127.0.0.1 --directory dashboard
```

4. Open [NSE Momentum](http://127.0.0.1:8182/).
5. Select **Performance**.
6. Select a strategy.
7. Select a period.
8. Move **Inspect month** to compare the strategy with the index.
9. Select **Show drawdown** to see the loss from each previous peak.

## Dashboard views and CSV files

Start the local server before you open the links in the table. Select **Export CSV** to get the data for the active view.

| View | Use | CSV file |
| --- | --- | --- |
| [Performance](http://127.0.0.1:8182/#performance) | Compare growth and drawdown by month. | `nse-performance.csv` |
| [Risk](http://127.0.0.1:8182/#risk) | Compare annualized returns over successive windows. | `nse-risk.csv` |
| [Stress test](http://127.0.0.1:8182/#stress) | Set the best monthly returns to zero. | `nse-stress.csv` |
| [Rankings](http://127.0.0.1:8182/#ranks) | Check the price history and financial results for a share. | `nse-ranks.csv` |
| [Basket](http://127.0.0.1:8182/#basket) | Compare daily returns for the basket and its shares. | `nse-basket.csv` |
| [Method](http://127.0.0.1:8182/#method) | Check the formulas, assumptions and data limits. | None |

The CSV files use decimal returns. For example, `0.05` means 5%. The **Risk** file contains one row per window. The **Basket** file gives the weight of each share in its column heading.

## Historical results

The table shows the compound annual growth rate (CAGR) from the [saved monthly curves](results/curves.json). Each period starts with one unit of capital.

| Period | Momentum | Nifty 50 | Months |
| --- | ---: | ---: | ---: |
| Feb 2016 to Dec 2020 | 16.16% | 13.31% | 59 |
| Jan 2021 to Oct 2026 | 35.55% | 8.95% | 70 |
| Full period | 26.31% | 10.92% | 129 |

An initial ₹1 lakh grew to ₹12,31,670 for momentum and ₹3,04,790 for Nifty. The largest monthly drawdowns were 25.92% and 29.34%, respectively. Losses within a month can exceed these values.

The [strategy comparison](results/tests.json) selects periods by signal date. Its first period has 60 months and ends in January 2021. It gives 14.9% for momentum. The table above ends in December 2020.

The [main model](scripts/buf.py) keeps a share while it ranks in the top 40. The choice came from the original prices. With corrected prices, a stricter rule that sells below rank 20 returns 27.0%. The study keeps the first choice, because a change after the result would add hindsight.

## Price correction

Results before 24 December 2026 used uncorrected prices. The NSE daily files do not adjust the previous close for stock splits and bonus issues. A 1-for-10 split therefore appeared as a 90% loss. Bajaj Finance fell from ₹11,393.30 to ₹1,162.80 on 8 September 2016 for this reason, and the model held the share.

The [correction](scripts/splits.py) applies 834 ratios from [official notices](data/splits_bonuses.csv) and joins 256 [renamed symbols](data/renames.csv). A rename otherwise removes a share from the ranking for about a year.

| Momentum · top 20 | Original prices | Splits corrected | Splits and renames corrected |
| --- | ---: | ---: | ---: |
| Feb 2016 to Dec 2020 | 14.13% | 15.29% | 16.16% |
| Jan 2021 to Oct 2026 | 23.63% | 34.57% | 35.55% |
| Full period | 19.19% | 25.38% | 26.31% |
| Largest monthly drawdown | 31.75% | 26.75% | 25.92% |
| Ten best months set to zero | 5.55% | 10.65% | 11.48% |

The equal-weight portfolio rises from 9.84% to 13.73%. The Nifty 50 figure stays at 10.92%. The [original results](results/original/) remain in the repository.

A second implementation, written from the rules below, gives the same split-corrected returns within 0.01 percentage points in every month. The renamed symbols have not had that second check.

Two errors remain. Demergers are not adjusted, so the model records a 54% one-day fall in STAR on 6 December 2024. The BSE files have the split error too, and the notices cover NSE shares only. The BSE result in the comparison is uncorrected.

### Shares that stopped trading

The model values a share that stops trading at its last price. This affected 12 of 1,900 monthly positions in the original results. Eight shares changed symbol and four merged into another company. None was an insolvency.

| Loss applied to every affected position | Original prices | Corrected prices |
| ---: | ---: | ---: |
| None | 19.19% | 26.31% |
| 20% | 17.87% | 25.96% |
| 50% | 15.88% | 25.44% |
| 100% | 12.55% | 24.56% |

Three affected positions remain after the renames are joined. The [test](scripts/delisting.py) is a stress case. Holders of the merged companies received shares in the new company.

## Risk and statistical tests

1. Select [Risk](http://127.0.0.1:8182/#risk).
2. Select **Momentum · top 20**.
3. Select **Full period**.
4. Set the window to 12 months.
5. Move **Inspect window** to compare annualized returns.
6. Set the annual cash rate to zero.
7. Open **Compare all lag assumptions**.

The strategy beat Nifty in 86 of 118 windows. Adjacent windows share 11 months. The observations are dependent.

The market regression uses monthly returns in excess of the cash rate. The intercept is monthly alpha. The slope is market beta. The model uses Newey–West standard errors with Bartlett weights.

| Measure | Result |
| --- | ---: |
| Annualized volatility | 20.63% |
| Sharpe ratio at zero cash rate | 1.24 |
| Beta | 0.361 |
| Monthly alpha | 1.785% |
| R² | 8.10% |
| Historical monthly value at risk (95%) | 6.63% |
| Historical monthly expected shortfall (95%) | 11.28% |

The approximate 95% interval for alpha excludes zero at zero, three, six and twelve lags. The regression uses one market factor. It does not adjust for size or value, or for the choice of this strategy among several.

The bootstrap uses 2,000 samples of paired monthly returns. Each block starts at a random month. The first month follows the last month when a block crosses the end of the sample.

With six-month blocks, the central 95% range of the annualized return difference is −0.64 to +34.82 percentage points. The range includes zero. The bootstrap cannot remove the effect of strategy selection.

The historical loss estimates use the worst 5% of observations. The calculation rounds the observation count up. Value at risk is the smallest loss in this group. Expected shortfall is the mean loss in the group.

## Stress test

1. Select **Momentum · top 20**.
2. Select **Full period**.
3. Select **Stress test**.
4. Set **Best months set to zero** to 10.
5. Check the annualized return of 11.48%.
6. Select **Export CSV** to inspect the monthly results.

With those ten months set to zero, the lead over the Nifty 50 falls from 15.39 to 0.56 percentage points a year. Most of the lead comes from a few months.

The test replaces the largest positive returns with zero. The benchmark and the number of months stay the same. The test uses hindsight. The CSV file gives the original return and a flag for each change.

## Portfolio rules

The [main model](scripts/buf.py) excludes exchange-traded funds. Each share must have at least 240 observations in 252 sessions. The minimum price is ₹20. The minimum median daily turnover over 60 sessions is ₹5 crore.

The score is the price return from 252 sessions ago to 21 sessions ago divided by annualized volatility. The model retains shares in the top 40. It fills vacancies in rank order up to 20 equal positions.

The model holds cash when Nifty closes below its 200-session average. The portfolio uses next-session prices after each signal. The index uses month-end closes. The dates of the individual trades can differ from the benchmark dates.

The two momentum models apply a 0.6% round-trip cost to turnover. The second model uses a ₹1 crore turnover limit and three additional conditions.

- Sales growth of at least 15%
- Positive profit
- Debt-to-equity ratio of 1.5 or less

The equal-weight portfolio has no market trend filter or transaction cost. The [comparison](results/tests.json) also includes BSE shares and alternative exit rules.

## Stock rankings

1. Select **Rankings**.
2. Type a symbol in the search field.
3. Select a sort order.
4. Select **Export CSV** to get the visible rows.

Each small chart shows adjusted prices over 252 sessions. Each chart has its own price scale. A gap indicates a missing price.

The [snapshot](results/shortlist.json) contains 40 shares. The rank is independent of the selected period. The actual portfolio can contain different shares because the exit rule retains earlier positions.

## Stock analysis and portfolio risk

1. Select **Rankings**.
2. Select a symbol.
3. Open **Financial history and ownership**.
4. Select **Add to basket** for a share outside the basket.
5. Select **View basket**.
6. Select a symbol in the risk table to highlight its part of the chart.
7. Select **Capital weight** to see the share of capital.
8. Select **Variance share** to see the contribution to risk.

The basket can contain up to ten shares. Each color identifies one share in the chart and the table. If a variance contribution is negative or unavailable, the chart shows capital weights. The table retains the individual results.

![Basket with five equal weights and different contributions to portfolio variance](docs/basket.png)

### Example with equal weights

1. Select **Reset basket** to restore the first five shares.
2. Select **Variance share**.
3. Select **STLTECH** in the table.
4. Compare its variance share with the variance share of **SBC**.

Each share has a capital weight of 20%. STLTECH contributes 28.00% of the portfolio variance. SBC contributes 7.73%. The example uses 252 sessions through 27 November 2026.

### Compare portfolio weights

1. Compare the test volatility for the three methods.
2. Change **Covariance shrinkage** to check the effect on the minimum-variance portfolio.
3. Open **Inspect weights and export the comparison**.
4. Select **Export weights**.

The file `weights-YYYY-MM-DD.csv` contains one row per share. The date is the last session of the training period.

The dashboard uses split-corrected closes from the [NSE daily files](dataset/nse_daily/). Each daily return needs two consecutive positive, finite prices for every share. A missing or invalid price excludes both adjacent returns from the full basket. The display gives the number of usable sessions.

The first table uses all selected sessions. Each variance contribution equals the portfolio weight times covariance with the basket divided by portfolio variance. The daily risk estimates use constant weights.

The next table uses the first two thirds of aligned sessions to calculate weights. The model tests those weights on the last third. The minimum-variance model prohibits short positions. Its maximum weight is the greater of 35% and one divided by the number of shares.

For a separate calculation with [analysis.mjs](dashboard/analysis.mjs), supply at least four complete sessions to `holdout`. Each session must contain one return for each share in the same order. For `uncertainty`, use paired monthly returns and a block length from one month to the sample length.

```text
Minimize     wᵀ Σ* w
Subject to   Σ wᵢ = 1     and     0 ≤ wᵢ ≤ max(0.35, 1/N)
Σ* = (1 − λ) Σ + λ diag(Σ)
Effective holdings = 1 / Σ wᵢ²
```

The solver uses projected gradient descent. The initial shrinkage parameter λ is 25%. The model uses 252 sessions per year to annualize volatility.

| Initial five shares | Training volatility (168 sessions) | Test volatility (84 sessions) |
| --- | ---: | ---: |
| Equal weight | 32.68% | 27.77% |
| Inverse volatility | 28.54% | 25.70% |
| Minimum variance | 28.70% | 25.56% |

The inverse-volatility portfolio had the lowest training volatility. The minimum-variance portfolio had the lowest test volatility. The weight limit and shrinkage can keep minimum variance above the lowest training volatility. The ranking date follows most of these observations. The comparison contains hindsight in share selection. It excludes transaction costs and taxes.

## Data and limits

- [Price data](data/nse_month_end.csv.gz) contain monthly prices and turnover. These prices are not corrected for splits. Use `from_dataset.py` for corrected prices.
- [Company results](data/fundamentals/) can include later revisions. These changes can introduce hindsight.
- [Additional data](dataset/README.md) include company and financial tables.
- [Other studies](results/) include the rounding pattern and price pullback tests.

The dashboard uses historical results. It has no live prices. To repeat the backtest, supply a daily Nifty 50 file and follow the [script guide](scripts/README.md). The repository contains the other inputs for the momentum model.

The dashboard calculates monthly returns from successive wealth values. The first return uses an initial value of one.

```text
CAGR = (final wealth / initial wealth) ^ (12 / months) − 1
Drawdown = current wealth / highest wealth to date − 1
```

## Verification

1. Push **Ctrl+C** to stop the local server.
2. Install Node.js 20 or a later version.
3. Use `python3 build.py` to rebuild the three dashboard data files.
4. Use `node --test test.mjs` to check the results.

The tests compare the saved curves and rankings with the research files. They check returns, drawdowns, regression estimates and loss measures. They also check missing prices, portfolio constraints and the separation of training and test data. Historical performance does not predict future results.
