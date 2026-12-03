# Rounding bottom breakout + retest: backtest and live scan (data to 27 Nov 2026)

## Setup tested
- **Rounding bottom** (daily, adjusted prices): base of 120, 180 or 250 sessions. Rim = highest high in the first 20% of the base; lowest low sits in the middle half and is 15-50% below the rim; closes fit a U shape (quadratic, R² ≥ 0.6); nothing in the base trades more than 2% above the rim.
- **Breakout**: first close ≥ 1% above the rim. Share must trade ≥ ₹1 Cr/day (60-day median).
- **Retest**: within 60 sessions the share first runs ≥ 5% above the rim, then a low comes back to within 3% of the rim, then within 10 sessions a day closes above the prior day's high and above the rim. Buy next day's open.
- **Fail**: any close more than 5% under the rim before the retest = failed breakout (no trade).
- **Exit**: close more than 7% under the rim (sell next open), else hold up to 250 sessions (~1 year).
- Universe: all 4,160 NSE shares 2015-26. BSE-only shares were left out because the BSE file has no high/low or delivery data.

## Results (2015 to Nov 2026)
- 869 rounding-bottom breakouts. 564 (65%) gave a retest entry, 223 (26%) failed first, the rest never came back.
- Hold up to 1 year with stop: 531 closed trades, **36% win, average +14.8% per trade, median −11%**, avg 131 days held. Nifty over the same days: +6.6%. Edge +8 pts per trade, but it comes from a few big winners (top 5% of trades are +119% or more; without them the average is +5.8%).
- Exit on reaching the measured move (rim + depth): 50% win, avg +4.3%, 58 days.
- Trail 20% from peak: 37% win, avg +8.9%.
- **Heavy delivery volume on the breakout did not help.** Delivery ≥ 3x the 50-day average: avg +15.7% (hold), +4.0% (target). Delivery < 1.5x: +12.0% / +4.2%. No real difference.
- **Waiting for the retest did not beat buying the breakout itself.** Buying the day after the breakout with the same stop: 736 trades, 35% win, avg +15.7%.
- Nifty above its 200 DMA at entry helped a little: avg +16.6% vs +14.8%.
- **Very regime dependent**: good years 2016-17, 2020, 2022-23 (+35-39% avg); bad years 2018-19, 2024 (−11 to −12%). 2025 +3%, 2026 −1.5% so far (40 stopped out, 29 still open at +15%). See backtest_by_year.png.

## Live scan, 27 Nov 2026
See live_retest_2026-11-27.csv and the PNG chart per share (3 supports green, 3 resistances purple, rim red, stop dotted).
Breakouts in the last 90 sessions: 30. Of these 11 already failed. Names now retesting (no close > 7% under rim since breakout, ran ≥ 5% above it, back within 5% of it in the last 10 sessions, close −5% to +10% from rim):
ALICON, IGPL, GMMPFAUDLR, JGCHEM, KRONOX; ISGEC is a fresh breakout (25 Nov) with weak delivery, watch only.

Scripts: load.py, mto.py, detect.py, bt.py, an.py, base.py, live.py, report.py, chart_bt.py (in repo scripts/rounding_retest/).

## Update 30 Nov: no time limit, trailing stop, targets 2x-10x (trail.py, scale.py)
Same 564 retest entries, exit only on the stop (close < 0.93 x rim) or a trailing stop from the highest close; no time limit.

| Rule | Win | Avg/trade | Median | Avg days | Nifty same days | Exits ≥2x | ≥3x | ≥5x |
|---|---|---|---|---|---|---|---|---|
| Trail 15% | 40% | +6.2% | −5% | 84 | +2.4% | 12 | 2 | 0 |
| Trail 20% | 39% | +10.1% | −8% | 121 | +4.4% | 23 | 6 | 0 |
| Trail 25% | 37% | +9.8% | −9% | 153 | +4.2% | 26 | 7 | 0 |
| Trail 30% | 34% | +9.4% | −11% | 183 | +4.5% | 28 | 11 | 0 |
| Trail 40% | 32% | +12.7% | −12% | 241 | +5.9% | 40 | 16 | 3 |
| Sell 1/5 each at 2x,3x,5x,10x + trail 40% | 32% | +13.5% | −12% | | | | | |

- Highest price ever reached after entry: 98 of 564 trades touched 2x, 31 touched 3x, 7 touched 5x, none touched 10x.
- Biggest wins (trail 30%): RVNL 2022 +391%, ABB 2021 +325%, PERSISTENT 2020 +299%, KIRLOSENG 2022 +275%.
- About 15 of the worst losses (−40% to −85%, e.g. KIMS, HDFCAMC, VRLLOG, NMDC) look like bonus/split adjustment errors in the price file, so true results are a bit better (trail 30% without them: +11.2% avg).
- Selling parts at targets changed little versus a pure trail; wider trails let the rare multibaggers run.

## Update 30 Nov (2): STRICT rounding-bottom shape (Ansh: earlier picks were not rounding bottoms)
detect3.py: base 6-18 months; weekly closes fit a U with R² ≥ 0.75; wiggle around the U ≤ 17% of depth; lowest week in the middle 30-70%; ≥ 15% of weeks in the bottom quarter (flat bottom); no 4-week move bigger than 60% of the depth (no V); last 10% of the base already near the rim; depth 18-55%. Visually checked (strict/ grids).
- Only 111 breakouts in all NSE 2015-26 (vs 869 before). 89 gave a retest entry, 12 failed first.
- No time limit, stop close < 0.93 x rim, trailing stop from highest close (trades with split errors dropped):
  - Buy at breakout, trail 30%: 108 trades, 30% win, avg +21.0%, median −9%, ~6 months, Nifty +3.8%.
  - Buy after retest, trail 30%: 87 trades, 31% win, avg +23.7%, median −10%.
  - Trail 25%: +16.9% / +18.0%; trail 40%: +16.4% / +18.2%.
  - Ever reached 2x: 19, 3x: 7, 5x: 3, 10x: 0. Best: WELCORP 2023 7.7x, ABB 2021 4.4x, BSE 2023 3.6x.
  - By year: great in 2021 and 2023 (+56% avg, 58% win), losing in 2024-26 (45 trades, ~8-11% win).
- Live (strict) list: live_strict_2026-11-27.csv and strict/*.png.

## Update 30 Nov (3): shape tested on DAILY candles (Ansh's ask), detect_d.py
Same rules on daily closes (20-day moves for the no-V test), bases 3-18 months, fit R² ≥ 0.70. 55 breakouts 2015-26.
- Breakout entry, trail 40%: 53 trades, 28% win, avg +23.3%, Nifty +2.1%. Trail 30%: 32% win, +14.9%.
- Retest entry, trail 30%: 40 trades, 30% win, avg +15.0%.
- Ever hit 2x: 12, 3x: 5, 5x: 1, 10x: 0.
Live 27 Nov: NEULANDLAB, IIFL, COFORGE (retesting), SONACOMS (ran +38%, no retest). Forming: DLF (−5%), JKCEMENT (−5%), ACE (−8%), AARTIDRUGS (−10%). live_daily_2026-11-27.csv.

## Update 30 Nov (4): exits at resistance zones T1/T2/T3 (tgt.py)
T1-T3 = the 3 nearest swing-high resistance zones above the rim from the prior 3 years (filled with rim + 1/2/3x base depth when price is near all-time highs). Buy at breakout, sell 1/3 at each.
- T1 → stop to cost, T2 → stop to T1: daily-shape 47 trades, 53% win, avg +1.9% (Nifty +1.3%); weekly-shape 96 trades, avg +2.4%. Hit T1 57-60%, T2 26-28%, T3 15-19%. Median T1 only +8-9% away.
- Keep stop under rim until T2: avg +2.7% / +4.0%.
- 1/3 at T1, 1/3 at T2, last 1/3 trails 30%: avg +5.9% / +8.6%.
- Compare pure trailing stop (no targets): +15% to +23%. Nearby resistance targets cut the few big winners that make this setup pay.
Live targets: strict/targets_T1_T3_2026-11-27.csv.

## Update 30 Nov (5): split/bonus data fix + yearly chart (fixadj.py, yoy.py)
Fixed 2,523 unadjusted split/bonus days (one-day moves beyond −30%/+45%, impossible under NSE price bands) and switched the Nifty comparison to the Nifty 50 index (NIFTYBEES had split errors). Daily-candle rounding bottoms, 57 breakouts:
- Buy on breakout, 40% trail: 57 trades, 32% win, avg +28.0% vs Nifty +10.7% over same days.
- Buy after retest, 30% trail: 43 trades, 30% win, avg +17.1% vs Nifty +9.9%.
- Lost money in every buying year 2024-26 (all 0% win except one 2026 breakout trade still open).
Chart: strict/yearly_bought_vs_nifty.png. Earlier sections used the unfixed data, so their averages are slightly understated.
