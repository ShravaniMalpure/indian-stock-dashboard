"""Data validation. Returns a list of issue strings (empty list = clean)."""
import pandas as pd

REQUIRED = ["date", "symbol", "open", "high", "low", "close", "volume"]


def validate(df, rolling_window=None):
    issues = []
    missing_cols = [c for c in REQUIRED if c not in df.columns]
    if missing_cols:
        return [f"missing columns: {missing_cols}"]
    price_cols = ["open", "high", "low", "close"]
    for c in price_cols + ["volume"]:
        n = int(df[c].isna().sum())
        if n:
            issues.append(f"{n} missing values in {c}")
    for c in price_cols:
        n = int((df[c] <= 0).sum())
        if n:
            issues.append(f"{n} zero/negative values in {c}")
    if (df["volume"] < 0).any():
        issues.append("negative volume")
    d = pd.to_datetime(df["date"], errors="coerce")
    if d.isna().any():
        issues.append(f"{int(d.isna().sum())} unparseable dates")
    dup = int(df.duplicated(["symbol", "date"]).sum())
    if dup:
        issues.append(f"{dup} duplicate (symbol, date) rows")
    for sym, g in df.assign(date=d).groupby("symbol"):
        if not g["date"].is_monotonic_increasing:
            issues.append(f"{sym}: dates not in ascending order")
        if rolling_window is not None and len(g) < rolling_window:
            issues.append(f"{sym}: only {len(g)} rows, fewer than rolling window {rolling_window}")
    bad = df[(df["high"] < df[["open", "close", "low"]].max(axis=1)) | (df["low"] > df[["open", "close", "high"]].min(axis=1))]
    if len(bad):
        issues.append(f"{len(bad)} rows violate high>=max(open,close) / low<=min(open,close)")
    return issues


def find_calendar_gaps(df, calendar):
    """Per symbol, trading-calendar dates that have no row (missing sessions)."""
    out = {}
    for sym, g in df.groupby("symbol"):
        miss = calendar.difference(pd.DatetimeIndex(pd.to_datetime(g["date"])))
        if len(miss):
            out[sym] = list(miss)
    return out
