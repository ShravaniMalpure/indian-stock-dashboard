# Indian-equity-style Market Dashboard (SIMULATED data, educational)
> All prices are **simulated** for fictional symbols (SIMAUTO, SIMBANK, SIMTECH, SIMPHARMA, SIMENERGY). They are not NSE/BSE data. This is not a trading or recommendation tool and makes no predictions.

**Problem.** Show how to turn daily OHLCV data into return, moving-average, volatility, drawdown and volume analytics with correct handling of windows, gaps and look-ahead.

## Run
Windows (PowerShell): `py -m venv .venv; .venv\Scripts\activate; pip install -r requirements.txt; python -m stockdash all; python -m unittest discover -s tests -v`
Linux/macOS: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python -m stockdash all && python -m unittest discover -s tests -v`
Then open `reports/dashboard.html` (static, no server or internet needed) and use the symbol and date filters.

## Outputs
`data/simulated_ohlcv.csv`, `reports/summary_by_symbol.csv`, `reports/metrics_daily.csv`, `reports/dashboard.html`, `reports/figures/*.png`.

## Tests (17, stdlib unittest)
Hand-calculated fixture (returns, cumulative return, drawdown, SMA, volatility), no-look-ahead check, validation of missing/zero/duplicate/misordered/inconsistent rows and short windows, calendar gaps, generator determinism, and a check that the dashboard's JavaScript matches pandas (needs `node`).

## Evidence and limits
Per-symbol numbers in `reports/summary_by_symbol.csv` describe only this simulated seed; differences between symbols are random-process outcomes, not findings about real markets. See `docs/methodology.md` for definitions, the 252-day assumption, calendar and corporate-action caveats. Licence: not chosen (see `LICENSE_NOTE.md`).
