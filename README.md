# Stock Market Performance Dashboard (Indian-Equity-Style, Simulated Data)

**Turn daily OHLCV price data into returns, moving averages, volatility, drawdown and volume analytics, and explore them in a self-contained interactive HTML dashboard.**

> **All prices are simulated** for five fictional symbols (SIMAUTO, SIMBANK, SIMTECH, SIMPHARMA, SIMENERGY). They are not NSE/BSE data.
> This is not a trading or recommendation tool and makes no predictions.

**Tech:** Python 3.10+ · pandas · NumPy · matplotlib · vanilla HTML/JavaScript dashboard (no server, no internet) · unittest · GitHub Actions workflow (written, not yet run remotely)

## The problem
Stock analytics are easy to get subtly wrong: rolling windows computed with look-ahead, gaps forward-filled across holidays, or volatility annualised with the wrong convention.
This project shows the standard market metrics computed correctly and checked against hand-calculated values.

## What it does
1. **Generate** 5 years (2021-01-01 to 2025-12-31) of daily OHLCV for five fictional symbols using seeded geometric Brownian motion, on a weekday calendar minus four simulated holidays.
2. **Validate** the data: missing, zero, duplicate, misordered and price-inconsistent rows, short windows, and calendar gaps.
3. **Compute metrics** per symbol: daily return, cumulative return, SMA 20 / 50, 30-day annualised volatility (x sqrt(252)), drawdown, volume ratio vs 50-day average.
4. **Report**: summary CSV, daily metrics CSV, three charts, and `reports/dashboard.html` with a symbol selector and date-range filter.

## Sample data (first rows of `data/simulated_ohlcv.csv`, 6,450 rows)
| date | symbol | open | high | low | close | volume | is_simulated |
|---|---|---:|---:|---:|---:|---:|---|
| 2021-01-01 | SIMAUTO | 798.09 | 801.72 | 783.26 | 786.84 | 1,350,199 | True |
| 2021-01-04 | SIMAUTO | 790.33 | 812.45 | 784.15 | 806.14 | 2,569,067 | True |
| 2021-01-05 | SIMAUTO | 809.31 | 811.26 | 782.33 | 784.21 | 2,445,222 | True |
| 2021-01-06 | SIMAUTO | 782.43 | 785.34 | 770.94 | 773.81 | 1,426,135 | True |

One computed row from `reports/metrics_daily.csv` (SIMAUTO, once all windows have filled):

| date | close | daily_return | sma_20 | sma_50 | volatility_ann | cum_return | drawdown | volume_ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021-05-24 | 927.07 | 0.0167 | 870.30 | 854.18 | 0.2622 | 0.1782 | 0.0000 | 1.59 |

## Sample output (actual numbers, `reports/summary_by_symbol.csv`)
| symbol | trading days | total return | CAGR | annualised volatility | max drawdown |
|---|---:|---:|---:|---:|---:|
| SIMAUTO | 1,290 | +39.9% | 7.0% | 26.4% | -28.8% |
| SIMBANK | 1,290 | -24.9% | -5.6% | 21.4% | -43.3% |
| SIMENERGY | 1,290 | +276.6% | 30.4% | 33.2% | -33.3% |
| SIMPHARMA | 1,290 | +136.1% | 18.8% | 23.7% | -27.0% |
| SIMTECH | 1,290 | -44.3% | -11.1% | 28.4% | -61.0% |

These differences are outcomes of one random seed, not findings about any sector or real market.

### Charts (in `docs/images/`, produced by the project's own run)
![Cumulative return since first day](docs/images/01_cumulative_return.png)
![Drawdown from running peak](docs/images/02_drawdown.png)
![30-day rolling annualised volatility](docs/images/03_volatility.png)

## How to run
```
# Windows (PowerShell)
py -m venv .venv; .venv\Scripts\activate; pip install -r requirements.txt
python -m stockdash all
python -m unittest discover -s tests -v

# Linux / macOS
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python -m stockdash all && python -m unittest discover -s tests -v
```
Then open `reports/dashboard.html` in any browser (static file, no server or internet needed) and use the symbol and date filters.
Steps can also be run singly: `python -m stockdash generate|validate|report`.

## Repository layout
- `stockdash/` package: `generate.py`, `validate.py`, `metrics.py`, `report.py`, `config.py`
- `data/simulated_ohlcv.csv` generated prices
- `reports/` dashboard, summary and daily-metric CSVs, figures; `docs/images/` copies of the charts for this README
- `docs/methodology.md` definitions, the 252-day assumption, calendar and corporate-action caveats
- `tests/` fixtures and unit tests

## Tests
17 unittest tests: a hand-calculated fixture (returns, cumulative return, drawdown, SMA, volatility), a no-look-ahead check (changing a future price leaves past values unchanged), validation of missing/zero/duplicate/misordered/inconsistent rows and short windows, calendar gaps, generator determinism, and a check that the dashboard's JavaScript matches pandas (needs `node`).
Command: `python -m unittest discover -s tests -v`.
Re-run while updating this README: **17 tests, OK** (Linux, Python 3.10, with `node` available).

## Limitations and what is not verified
- Simulated data cannot show real market behaviour; which symbol "won" is an artefact of the random seed.
- Simulated holidays are four fixed dates; the real exchange calendar differs. There are no splits, bonuses or dividends. Real data would need corporate-action adjustment first, which this project does not do.
- The 252 trading-day annualisation is an assumption.
- `reports/dashboard.html` has not been viewed in a browser by the author of this README update, and there is no dashboard screenshot yet; the charts above are the matplotlib figures.
- The GitHub Actions workflow has never run remotely, nothing has been pushed, and no licence is chosen yet (`LICENSE_NOTE.md`).
