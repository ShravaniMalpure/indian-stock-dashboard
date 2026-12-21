"""Usage: python -m stockdash [generate|validate|report|all]"""
import sys
import pandas as pd
from . import config as C
from .generate import generate, trading_calendar
from .validate import validate, find_calendar_gaps
from .metrics import add_metrics, summarize
from .report import export

CSV = C.DATA_DIR / "simulated_ohlcv.csv"


def main(cmd="all"):
    if cmd in ("generate", "all"):
        C.DATA_DIR.mkdir(exist_ok=True)
        generate().to_csv(CSV, index=False)
        print(f"wrote {CSV}")
    if cmd in ("validate", "report", "all"):
        df = pd.read_csv(CSV, parse_dates=["date"])
        issues = validate(df, rolling_window=max(C.VOL_WINDOW, C.VOLUME_WINDOW) + 1)
        gaps = find_calendar_gaps(df, trading_calendar())
        print("validation issues:", issues or "none", "| calendar gaps:", gaps or "none")
        if issues:
            sys.exit(1)
    if cmd in ("report", "all"):
        m = add_metrics(df)
        s = summarize(m)
        export(m, s)
        print(s.to_string(index=False))
        print("wrote reports/dashboard.html, summary_by_symbol.csv, metrics_daily.csv, figures/")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
