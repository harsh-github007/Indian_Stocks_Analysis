# Research scripts

Run every script from the repository root with Python 3.10 or later and NumPy. The pattern studies also need pandas and Matplotlib.

Scripts read committed inputs from `data/` and `dataset/`. They write to `work/`, which Git ignores, so a rerun cannot overwrite a published file. Set `NSE_WORK` to use another directory.

## Reproduce the momentum result

You need one file that is not in the repository: daily Nifty 50 levels. Save it as `work/nifty_daily.json` or set `NIFTY_DAILY`. The format is a JSON list of `[date, open, high, low, close, ...]`, and the file must cover January 2015 to October 2026, including the weekend sessions in `data/weekend_sessions.csv`.

```sh
export NIFTY_DAILY=/path/to/nifty_daily.json
python3 scripts/from_dataset.py --fix-splits --join-renames --add-weekends --fix-demergers
python3 scripts/bt3.py            # company results known at each month end
python3 scripts/export.py         # curves.json
python3 scripts/tables.py         # tests.json and years.json
python3 scripts/shortlist.py      # shortlist.json
python3 scripts/delisting.py      # shares that stopped trading while held
```

The files in `work/` match `results/`. Copy them there and run `python3 build.py` to update the dashboard.

To get the figures in `results/original/`, run `from_dataset.py` without options and repeat the other steps. The momentum and Nifty curves match in all 129 months. The other two curves differ by less than 0.01%, because `dataset/` stores adjusted prices to four decimals.

| Script | Purpose |
| --- | --- |
| `paths.py` | File locations. No other script contains a machine path |
| `nifty.py` | Loads the Nifty file |
| `from_dataset.py` | Builds the price arrays, with the four optional corrections |
| `splits.py` | The corrections: splits, renamed shares, weekend sessions and demergers |
| `renames.py` | Builds `data/renames.csv` |
| `buf.py` | The main momentum model |
| `tables.py` | Strategy comparison and calendar years |
| `delisting.py` | Loss applied to shares that stopped trading |

## Known data problems

| Problem | Effect |
| --- | --- |
| `adj_close` ignores splits and bonus issues on both exchanges | NSE has a correction. BSE-only shares need another source of notices |
| `bse_only` marks some NSE shares as BSE-only before a change of symbol | The BSE study includes shares it should exclude |
| Twelve weekend sessions are missing from `dataset/` | `--add-weekends` restores the NSE closes. The other values stay unknown. `pull.py` now downloads these sessions |
| 564 of 4,374 company result files are empty | A failed download and a company without results look the same |
| `spike_pullback/spk2.py` finds the pullback low with prices from up to 80 sessions after the spike, then can enter before that window ends | The published spike results use future prices. Treat them as invalid until the test is rewritten |
| `adj_close` ignores demergers, rights issues and special dividends | `--fix-demergers` corrects 89 events on NSE. Smaller events and BSE-only shares are not corrected |

## Inputs that are not in the repository

| Input | Needed by | Source |
| --- | --- | --- |
| Nifty 50 daily file | Momentum, BSE and pattern studies | Any provider of index history |
| `work/days/`, `work/bse/days/` | `build.py`, `bsebuild.py`, `dataset.py` | `pull.py`, `bsepull.py`. Use `from_dataset.py` and `bse_from_dataset.py` instead |
| `work/fund2/` | `dataset2.py` | `fetch2.py` |
| `work/rounding_retest/deliv.pkl` | Delivery volume tests in both pattern folders | `rounding_retest/dl.sh` for each day, then `mto.py` |
| `work/rounding_retest/idx.pkl` | `rounding_retest/report.py` | Sector index closes. No script creates this file |
| `work/rounding_retest/bhav/` | `spike_pullback/append.py` | NSE full daily files, 30 November to 3 December 2026 |
