# Rounding bottom breakout: adopted rules (Ansh said "yes", 30 Nov 2026)

1. Shape on DAILY candles: base 3-18 months, smooth U (fit R² ≥ 0.70), flat bottom, lowest point in the middle, no sharp V, price climbs gradually back to the left rim (detect_d.py).
2. No liquidity floor (the earlier ₹1 Cr/day was not Ansh's rule). Breakout day: volume much higher than normal (≥ 3x the 50-day average tested best) and delivery % higher than normal. Check sector index is not falling; check valuation (P/E vs own history and sector).
3. Entry: buy on the first daily close ≥ 1% above the rim (or after the retest of the rim, which tested about the same).
4. Stop: daily close more than 7% under the rim.
5. Once the share is up 20% from the buy price, move the stop to the buy price.
6. Trailing stop: sell on a daily close 40% below the highest close. No time limit, no fixed targets (T1-T3 selling cut returns to ~+2-6%).
Backtest 2015-26 (57 trades): 33% win, avg +27.7% per trade, median −7.9%, worst −23%, best +718% (GABRIEL 2023). Lost money in 2024-26.
Analysis only; every order still needs Ansh's approval.

## Double rounding bottom (30 Nov 2026 test)
Two rounded lows within 8% of each other, bounce between them ≥ 35% of depth, same exits. 33 trades: 42% win, avg +30.2% (Nifty +8%). Require volume AND delivery ≥ 2x the 50-day average on the breakout day: 20 trades, 45% win, avg +41%. For SINGLE bottoms the volume filter hurt (≥2x +20% vs <2x +36%), so don't require it there.

## Volume + delivery % test, no liquidity floor (30 Nov, volfilt.py)
Single (75 trades): all +26.5% avg, 32% win. Volume ≥ 3x: 33 trades, 36% win, +21.7%, median −1.5% (fewer losers). Delivery % ≥ normal +10 pts: 7 trades, +7%.
Double (56 trades): all +19.9%, 36% win. Volume ≥ 3x: 33 trades, 39% win, +25.9%. Delivery % ≥ normal +5 pts: 10 trades, 40% win, +54.6%.
On high-volume breakout days delivery % is usually LOWER than normal (median 33-35% vs 50-53%): only 10 of 76 big-volume breakouts also had above-normal delivery %, so requiring both leaves almost no trades (Double: 6 trades, +64.5%; Single: 4 trades, +18%).
Shares under ₹1 Cr/day: singles same as others; doubles much worse (19 trades, +4.5%).
