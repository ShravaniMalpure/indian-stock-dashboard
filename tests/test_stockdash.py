import json, math, statistics, subprocess, unittest, re, shutil
from pathlib import Path
import numpy as np
import pandas as pd
from stockdash import config as C
from stockdash.generate import generate, trading_calendar
from stockdash.metrics import add_metrics, summarize
from stockdash.validate import validate, find_calendar_gaps

FIX = Path(__file__).parent / "fixtures" / "tiny.csv"


def fixture():
    return pd.read_csv(FIX, parse_dates=["date"])


class TestKnownValues(unittest.TestCase):
    def setUp(self):
        self.m = add_metrics(fixture(), sma_windows=(3,), vol_window=3, vol_avg=3, trading_days=252)

    def test_returns(self):
        r = self.m["daily_return"].tolist()
        self.assertTrue(math.isnan(r[0]))
        for got, want in zip(r[1:], [0.10, 0.10, -0.10, 0.10]):
            self.assertAlmostEqual(got, want, places=9)

    def test_cumulative_return(self):
        self.assertAlmostEqual(self.m["cum_return"].iloc[-1], 0.1979, places=9)

    def test_drawdown(self):
        self.assertAlmostEqual(self.m["drawdown"].min(), 108.9 / 121 - 1, places=9)
        self.assertEqual(self.m["drawdown"].iloc[2], 0)

    def test_sma_window_and_no_lookahead(self):
        s = self.m["sma_3"].tolist()
        self.assertTrue(math.isnan(s[0]) and math.isnan(s[1]))  # not enough history -> NaN, not partial
        self.assertAlmostEqual(s[2], (100 + 110 + 121) / 3, places=9)
        # changing a FUTURE price must not change past values
        df = fixture(); df.loc[4, "close"] = 1000.0
        m2 = add_metrics(df, sma_windows=(3,), vol_window=3, vol_avg=3)
        pd.testing.assert_series_equal(self.m["sma_3"][:4], m2["sma_3"][:4])

    def test_volatility(self):
        rets = [0.10, 0.10, -0.10]  # window of 3 returns ending on day index 3
        want = statistics.stdev(rets) * math.sqrt(252)
        self.assertAlmostEqual(self.m["volatility_ann"].iloc[3], want, places=9)
        self.assertTrue(math.isnan(self.m["volatility_ann"].iloc[2]))

    def test_summary(self):
        s = summarize(self.m).iloc[0]
        self.assertAlmostEqual(s["total_return"], 0.1979, places=9)
        self.assertEqual(s["trading_days"], 5)


class TestValidation(unittest.TestCase):
    def test_clean_fixture(self):
        self.assertEqual(validate(fixture()), [])

    def test_missing_price(self):
        df = fixture(); df.loc[2, "close"] = np.nan
        self.assertTrue(any("missing values in close" in i for i in validate(df)))

    def test_zero_price(self):
        df = fixture(); df.loc[1, "open"] = 0
        self.assertTrue(any("zero/negative" in i for i in validate(df)))

    def test_duplicate(self):
        df = pd.concat([fixture(), fixture().iloc[[0]]], ignore_index=True)
        self.assertTrue(any("duplicate" in i for i in validate(df)))

    def test_date_order(self):
        df = fixture().iloc[::-1].reset_index(drop=True)
        self.assertTrue(any("ascending" in i for i in validate(df)))

    def test_rolling_window_too_short(self):
        self.assertTrue(any("rolling window" in i for i in validate(fixture(), rolling_window=30)))

    def test_ohlc_consistency(self):
        df = fixture(); df.loc[0, "high"] = 50
        self.assertTrue(any("high>=" in i for i in validate(df)))

    def test_calendar_gap(self):
        df = fixture().drop(index=2)
        gaps = find_calendar_gaps(df, pd.DatetimeIndex(pd.to_datetime(fixture()["date"])))
        self.assertEqual(gaps["FIX"], [pd.Timestamp("2024-01-03")])


class TestGenerator(unittest.TestCase):
    def test_deterministic_and_clean(self):
        a = generate(); b = generate()
        pd.testing.assert_frame_equal(a, b)
        self.assertEqual(validate(a, rolling_window=51), [])
        self.assertTrue(a["is_simulated"].all())
        self.assertEqual(set(a["symbol"]), set(C.SYMBOLS))

    def test_calendar_excludes_weekends_and_holidays(self):
        cal = trading_calendar()
        self.assertTrue((cal.dayofweek < 5).all())
        self.assertNotIn(pd.Timestamp("2023-01-26"), cal)  # Thursday, simulated holiday


@unittest.skipUnless(shutil.which("node"), "node not installed")
class TestHtmlParity(unittest.TestCase):
    """The dashboard's in-browser JS maths must match the pandas pipeline for the full range."""
    def test_js_matches_python(self):
        html = (C.REPORT_DIR / "dashboard.html").read_text(encoding="utf-8")
        data = re.search(r"const DATA=(\{.*?\});const TD", html, re.S).group(1)
        js = ("const DATA=%s;const TD=252;const mean=x=>x.reduce((p,c)=>p+c,0)/x.length;"
              "const sd=x=>{const m=mean(x);return Math.sqrt(x.reduce((p,c)=>p+(c-m)**2,0)/(x.length-1))};"
              "const out={};for(const s in DATA){const c=DATA[s].close;const r=c.slice(1).map((v,i)=>v/c[i]-1);"
              "let pk=-1e18,mdd=0;c.forEach(v=>{pk=Math.max(pk,v);mdd=Math.min(mdd,v/pk-1)});"
              "out[s]={tot:c[c.length-1]/c[0]-1,vol:sd(r)*Math.sqrt(TD),mdd};}console.log(JSON.stringify(out));") % data
        res = json.loads(subprocess.run(["node", "-"], input=js, capture_output=True, text=True, check=True).stdout)
        summ = pd.read_csv(C.REPORT_DIR / "summary_by_symbol.csv").set_index("symbol")
        for s, v in res.items():
            self.assertAlmostEqual(v["tot"], summ.loc[s, "total_return"], places=4)
            self.assertAlmostEqual(v["vol"], summ.loc[s, "volatility_ann"], places=4)
            self.assertAlmostEqual(v["mdd"], summ.loc[s, "max_drawdown"], places=4)


if __name__ == "__main__":
    unittest.main()
