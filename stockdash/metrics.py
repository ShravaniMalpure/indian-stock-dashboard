"""Time-series metrics. Every rolling statistic uses only data up to and including day t (no look-ahead)."""
import numpy as np
import pandas as pd
from . import config as C


def add_metrics(df, sma_windows=C.SMA_WINDOWS, vol_window=C.VOL_WINDOW, vol_avg=C.VOLUME_WINDOW,
                trading_days=C.TRADING_DAYS_PER_YEAR):
    """df: one row per (symbol,date), sorted. Adds return, SMA, volatility, cumulative return, drawdown, volume trend."""
    df = df.sort_values(["symbol", "date"]).copy()
    out = []
    for sym, g in df.groupby("symbol", sort=False):
        g = g.copy()
        g["daily_return"] = g["close"].pct_change()
        for w in sma_windows:
            g[f"sma_{w}"] = g["close"].rolling(w, min_periods=w).mean()   # NaN until a full window exists
        g["volatility_ann"] = g["daily_return"].rolling(vol_window, min_periods=vol_window).std(ddof=1) * np.sqrt(trading_days)
        g["cum_return"] = g["close"] / g["close"].iloc[0] - 1
        g["drawdown"] = g["close"] / g["close"].cummax() - 1
        g["volume_avg"] = g["volume"].rolling(vol_avg, min_periods=vol_avg).mean()
        g["volume_ratio"] = g["volume"] / g["volume_avg"]
        out.append(g)
    return pd.concat(out, ignore_index=True)


def summarize(m, trading_days=C.TRADING_DAYS_PER_YEAR):
    """Aggregate table per symbol over the full period."""
    rows = []
    for sym, g in m.groupby("symbol"):
        r = g["daily_return"].dropna()
        years = (g["date"].iloc[-1] - g["date"].iloc[0]).days / 365.25
        total = g["close"].iloc[-1] / g["close"].iloc[0] - 1
        rows.append(dict(
            symbol=sym, first_date=g["date"].iloc[0].date(), last_date=g["date"].iloc[-1].date(), trading_days=len(g),
            total_return=total, cagr=(1 + total) ** (1 / years) - 1 if years > 0 else np.nan,
            volatility_ann=r.std(ddof=1) * np.sqrt(trading_days), max_drawdown=g["drawdown"].min(),
            avg_daily_volume=g["volume"].mean()))
    return pd.DataFrame(rows)
