# Indian Stocks Analysis — NSE momentum

The dashboard compares three portfolios with the Nifty 50 index. The study contains 129 monthly returns from February 2016 through October 2026. The stock rankings use a separate snapshot from 27 November 2026.

## Quick start

1. Install Python 3.8 or a later version.
2. Open a terminal in the root directory of the repository.
3. Use this command to start the server.

```sh
python3 -m http.server 8182 --bind 127.0.0.1 --directory dashboard
```

4. Open [NSE Momentum](http://127.0.0.1:8182/).
5. Select a strategy.
6. Select a period.
7. Move the **Inspect month** control to compare the two portfolios.
8. Select **Show drawdown** to see the loss from each previous peak.

## Historical results

The table shows the compound annual growth rate (CAGR) from the [saved monthly curves](results/curves.json). Each period starts with one unit of capital.

| Period | Momentum | Nifty 50 | Months |
| --- | ---: | ---: | ---: |
| Feb 2016 to Dec 2020 | 14.13% | 13.31% | 59 |
| Jan 2021 to Oct 2026 | 23.63% | 8.95% | 70 |
| Full period | 19.19% | 10.92% | 129 |

An initial ₹1 lakh grew to ₹6,60,270 for momentum and ₹3,04,790 for Nifty. The largest monthly drawdowns were 31.75% and 29.34%, respectively. Losses within a month can exceed these values.

The [original test table](results/tests.json) gives 12.9% for momentum in the first period. The dashboard uses the calendar dates in the exported curves. The original backtest selects periods by signal year. The original inputs are incomplete, so the cause of the full difference remains unconfirmed.

## Risk and statistical tests

1. Select [Risk](http://127.0.0.1:8182/#risk).
2. Select **Momentum · top 20**.
3. Select **Full period**.
4. Set the window to 12 months.
5. Move **Inspect window** to compare annualized returns.
6. Set the annual cash rate to zero.
7. Open **Compare all lag assumptions**.

The strategy beat Nifty in 77 of 118 windows. Adjacent windows share 11 months. The observations are dependent.

The market regression uses monthly returns in excess of the cash rate. The intercept is monthly alpha. The slope is market beta. The model uses Newey–West standard errors with Bartlett weights.

| Measure | Result |
| --- | ---: |
| Annualized volatility | 21.30% |
| Sharpe ratio at zero cash rate | 0.93 |
| Beta | 0.410 |
| Monthly alpha | 1.257% |
| R² | 9.81% |
| Historical monthly value at risk (95%) | 9.14% |
| Historical monthly expected shortfall (95%) | 11.59% |

The approximate 95% interval for alpha excludes zero at three lags. It includes zero at six and twelve lags. The regression uses one market factor. The result depends on the lag assumption.

The bootstrap uses 2,000 samples of paired monthly returns. Each block starts at a random month. The first month follows the last month when a block crosses the end of the sample.

With six-month blocks, the central 95% range of the annualized return difference is −6.94 to +27.40 percentage points. The range includes zero. The bootstrap cannot remove the effect of strategy selection.

The historical loss estimates use the worst 5% of observations. The calculation rounds the observation count up. Value at risk is the smallest loss in this group. Expected shortfall is the mean loss in the group.

## Stress test

1. Select **Momentum · top 20**.
2. Select **Full period**.
3. Select **Stress test**.
4. Set **Best months set to zero** to 10.
5. Check the annualized return of 5.55%.
6. Select **Export CSV** to inspect the monthly results.

The test replaces the largest positive returns with zero. The benchmark and the number of months stay the same. The test uses hindsight. The CSV file gives the original return and a flag for each change.

## Portfolio rules

The [main model](scripts/buf.py) excludes exchange-traded funds. Each share must have at least 240 observations in 252 sessions. The minimum price is ₹20. The minimum median daily turnover over 60 sessions is ₹5 crore.

The score is the price return from 252 sessions ago to 21 sessions ago divided by annualized volatility. The model retains shares in the top 40. It fills vacancies in rank order up to 20 equal positions.

The model holds cash when Nifty closes below its 200-session average. The portfolio uses next-session prices after each signal. The index uses month-end closes. The dates of the individual trades can differ from the benchmark dates.

The two momentum models apply a 0.6% round-trip cost to turnover. The second model uses a ₹1 crore turnover limit and three additional conditions.

- Sales growth of at least 15%
- Positive profit
- Debt-to-equity ratio of 1.5 or less

The equal-weight portfolio has no market trend filter or transaction cost. The [original comparison](results/tests.json) also includes BSE shares and alternative exit rules.

## Stock rankings

1. Select **Rankings**.
2. Type a symbol in the search field.
3. Select a sort order.
4. Select **Export CSV** to get the visible rows.

The [snapshot](results/shortlist.json) contains 40 shares. The rank is independent of the selected period. The actual portfolio can contain different shares because the exit rule retains earlier positions.

## Stock analysis and portfolio risk

1. Select **Rankings**.
2. Select a symbol.
3. Open **Financial history and ownership**.
4. Select **Add to basket** for a share outside the basket.
5. Open [Basket](http://127.0.0.1:8182/#basket).
6. Select **Reset basket** to use the first five shares.
7. Compare the test volatility for the three methods.
8. Change the covariance shrinkage to check the sensitivity of the result.

The dashboard uses adjusted closes from the [NSE daily files](dataset/nse_daily/). Each daily return needs two consecutive prices for each share. The model omits a session if any of these prices are absent. The display gives the number of usable sessions.

The first table uses all selected sessions. Each variance contribution equals the portfolio weight times covariance with the basket divided by portfolio variance. The daily risk estimates use constant weights.

The next table uses the first two thirds of aligned sessions to calculate weights. The model tests those weights on the last third. The minimum-variance model prohibits short positions. Its maximum weight is the greater of 35% and one divided by the number of shares.

```text
Minimize     wᵀ Σ* w
Subject to   Σ wᵢ = 1     and     0 ≤ wᵢ ≤ max(0.35, 1/N)
Σ* = (1 − λ) Σ + λ diag(Σ)
Effective holdings = 1 / Σ wᵢ²
```

The solver uses projected gradient descent. The initial shrinkage parameter λ is 25%. The model uses 252 sessions per year to annualize volatility.

| Initial five shares | Training volatility (168 sessions) | Test volatility (84 sessions) |
| --- | ---: | ---: |
| Equal weight | 33.67% | 34.80% |
| Inverse volatility | 29.31% | 31.26% |
| Minimum variance | 28.96% | 31.77% |

The minimum-variance portfolio had the lowest training volatility. The inverse-volatility portfolio had the lowest test volatility. The ranking date follows most of these observations. The comparison contains hindsight in share selection. It excludes transaction costs and taxes.

## Data and limits

- [Price data](data/nse_month_end.csv.gz) contain monthly prices and turnover. The adjustment uses the previous close from NSE.
- [Company results](data/fundamentals/) can include later revisions. These changes can introduce hindsight.
- [Additional data](dataset/README.md) include company and financial tables.
- [Other studies](results/) include the rounding pattern and price pullback tests.

The dashboard uses historical results. It has no live prices. The repository lacks the original Nifty daily file and some intermediate files. The [research scripts](scripts/) also use machine-specific paths. A complete new backtest needs these inputs and path changes.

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

The tests compare the dashboard data with the research files. They also check period boundaries, annual returns, drawdowns and the stress test. Historical performance does not predict future results.
