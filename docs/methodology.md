# Methodology and caveats
**Data.** `stockdash/generate.py` creates daily OHLCV for five fictional symbols (SIM*) via seeded geometric Brownian motion; volumes are lognormal. Range 2021-01-01 to 2025-12-31. The symbols are not NSE/BSE tickers and the parameters are not calibrated to real companies.
**Calendar.** Weekdays minus four fixed simulated holidays (26 Jan, 15 Aug, 2 Oct, 25 Dec). The real exchange calendar differs (movable holidays, special sessions). Missing sessions are detected by comparing to the calendar; non-trading days are never forward-filled.
**Metrics.**
- Daily return = close_t / close_{t-1} - 1.
- SMA(n) = mean of last n closes; NaN until n observations exist.
- Annualised volatility = sample std (ddof=1) of the last 30 daily returns x sqrt(252). 252 is an assumed trading-day count.
- Cumulative return = close_t / first close - 1 (in the HTML filter: relative to the first day of the selected range).
- Drawdown = close_t / running max close - 1; max drawdown is its minimum.
- Volume ratio = volume / 50-day average volume.
**Look-ahead avoidance.** Every rolling statistic at day t uses data up to t only (a test changes a future price and checks past values are unchanged). Nothing here forecasts.
**Corporate actions.** Simulated prices have no splits, bonuses or dividends. With real data, prices must be adjusted for these before computing returns, or returns around those dates will be wrong; this project does not do that.
**Limitations.** Simulated data cannot show real market behaviour; results (e.g. which symbol "won") are artefacts of the random seed. Educational only; not investment advice.
