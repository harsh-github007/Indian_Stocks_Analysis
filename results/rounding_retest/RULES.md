# Rounding bottom breakout: adopted rules (Ansh said "yes", 30 Nov 2026)

1. Shape on DAILY candles: base 3-18 months, smooth U (fit R² ≥ 0.70), flat bottom, lowest point in the middle, no sharp V, price climbs gradually back to the left rim (detect_d.py).
2. Liquidity ≥ ₹1 Cr/day. Check sector index is not falling; check valuation (P/E vs own history and sector).
3. Entry: buy on the first daily close ≥ 1% above the rim (or after the retest of the rim, which tested about the same).
4. Stop: daily close more than 7% under the rim.
5. Once the share is up 20% from the buy price, move the stop to the buy price.
6. Trailing stop: sell on a daily close 40% below the highest close. No time limit, no fixed targets (T1-T3 selling cut returns to ~+2-6%).
Backtest 2015-26 (57 trades): 33% win, avg +27.7% per trade, median −7.9%, worst −23%, best +718% (GABRIEL 2023). Lost money in 2024-26.
Analysis only; every order still needs Ansh's approval.
