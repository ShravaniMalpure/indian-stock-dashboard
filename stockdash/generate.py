"""Deterministic simulated daily OHLCV generator (geometric Brownian motion + volume noise)."""
import numpy as np
import pandas as pd
from . import config as C


def trading_calendar(start=C.START, end=C.END):
    """Weekdays minus a simulated holiday set (fixed dates each year: 26 Jan, 15 Aug, 2 Oct, 25 Dec).
    These are simplified stand-ins; the real exchange calendar differs."""
    days = pd.bdate_range(start, end)
    hol = {(1, 26), (8, 15), (10, 2), (12, 25)}
    return pd.DatetimeIndex([d for d in days if (d.month, d.day) not in hol])


def generate(seed=C.SEED, start=C.START, end=C.END, symbols=None):
    symbols = symbols or C.SYMBOLS
    cal = trading_calendar(start, end)
    n = len(cal)
    dt = 1.0 / C.TRADING_DAYS_PER_YEAR
    frames = []
    for i, (sym, p) in enumerate(symbols.items()):
        rng = np.random.RandomState(seed + i)
        z = rng.standard_normal(n)
        logret = (p["drift"] - 0.5 * p["vol"] ** 2) * dt + p["vol"] * np.sqrt(dt) * z
        close = p["start_price"] * np.exp(np.cumsum(logret))
        prev = np.concatenate([[p["start_price"]], close[:-1]])
        gap = rng.normal(0, 0.003, n)
        open_ = prev * np.exp(gap)
        spread = np.abs(rng.normal(0.006, 0.003, n))
        high = np.maximum(open_, close) * (1 + spread)
        low = np.minimum(open_, close) * (1 - spread)
        vol = p["base_volume"] * np.exp(rng.normal(0, 0.35, n) + 3.0 * np.abs(logret) / (p["vol"] * np.sqrt(dt)) * 0.1)
        frames.append(pd.DataFrame({
            "date": cal, "symbol": sym, "open": open_.round(2), "high": high.round(2),
            "low": low.round(2), "close": close.round(2), "volume": vol.round(0).astype("int64"),
            "is_simulated": True,
        }))
    return pd.concat(frames, ignore_index=True)
