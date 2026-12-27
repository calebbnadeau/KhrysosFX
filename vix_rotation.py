"""Rebuilds the "VIX Rotation 30" QQQ strategy posted by @WheelieInvestor, then runs the
same rules on the years before his test.

Rules and claimed results: https://x.com/WheelieInvestor/status/2136974362452599052
The first run downloads free daily prices (Yahoo Finance, Cboe) into ./data.
tbill.csv is the 3-month US Treasury bill rate, series TB3MS from the Federal Reserve.
Needs numpy and pandas. Research only, not advice.

    python vix_rotation.py
"""
import json
import urllib.request
from pathlib import Path
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
END = "2026-12-18"      # the last day in the post
COST = 0.0005           # 0.05% of every dollar traded, as in the post
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{}?period1=0&period2=1830000000&interval=1d"
CBOE = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"


def fetch(name, url):
    path = DATA / name
    if not path.exists():
        DATA.mkdir(exist_ok=True)
        print("downloading", name)
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(request, timeout=60).read())
    return path


def yahoo(name, symbol):
    """Daily open and close, adjusted for splits but not dividends."""
    r = json.loads(fetch(name + ".json", YAHOO.format(symbol)).read_text())["chart"]["result"][0]
    day = pd.to_datetime(np.array(r["timestamp"]), unit="s", utc=True).tz_convert("America/New_York")
    quote = r["indicators"]["quote"][0]
    table = pd.DataFrame({"open": quote["open"], "close": quote["close"]}, index=day.tz_localize(None).normalize())
    return table[~table.index.duplicated(keep="last")].astype(float)


def choose(days, qqq, ndx, vix, first, count, check_day=0):
    """At each close: how much TQQQ to hold, and whether to hide in T-bills instead."""
    record = ndx[max(0, first - 4999):first + 1].max()
    half_year_high = pd.Series(qqq).rolling(126, min_periods=1).max().to_numpy()
    at_high = np.flatnonzero(qqq >= half_year_high - 1e-12)
    week = days.isocalendar()
    week = (week.year * 100 + week.week).to_numpy()
    fear, dip, before, hide, day_of_week = [False] * 3, 0, None, False, 0
    share, hiding = np.zeros(count), np.zeros(count, bool)
    for k in range(count):
        i = first + k
        # 1. Fear: each VIX level switches on 10% TQQQ, and off again lower down
        for j, (on, off) in enumerate(((24, 18), (29, 22), (34, 27))):
            fear[j] = True if vix[i] >= on else False if vix[i] <= off else fear[j]
        # 2. Dip: how far the Nasdaq-100 is below its record
        record = max(record, ndx[i])
        drop = 100 * (1 - ndx[i] / record)
        if before is not None and drop > before:
            for level, target in ((10, 10), (15, 25), (20, 30), (30, 30), (40, 30)):
                if before < level <= drop:
                    dip = max(dip, target)
        elif before is not None and drop < before:
            for level, target in ((10, 25), (5, 10), (0, 0)):
                if before > level >= drop:
                    dip = min(dip, target)
        before = drop
        # 3. Once a week: hide if there has been no new high for 63 days and VIX is 22 or more
        day_of_week = 0 if k == 0 or week[i] != week[i - 1] else day_of_week + 1
        if k == 0 or day_of_week == check_day:
            last_high = at_high[np.searchsorted(at_high, i, "right") - 1]
            hide = i - last_high >= 63 and vix[i] >= 22
        share[k], hiding[k] = max(10 * sum(fear), dip) / 100, hide
    return share, hiding


def run(opens, closes, weights, start=1000.0):
    """Trade at the next open. Columns: QQQ, TQQQ, T-bill fund, cash."""
    shares = np.array([start / opens[0, 0], 0, 0, 0])
    now, value = np.array([1.0, 0, 0, 0]), np.zeros(len(opens))
    value[0] = shares @ closes[0]
    for i in range(1, len(opens)):
        want = weights[i - 1]
        if not np.array_equal(want, now):
            held = shares * opens[i]
            total = after = held.sum()
            for _ in range(30):     # costs come out of the same money being moved
                after = total - COST * np.abs(want * after - held)[:3].sum()
            shares, now = want * after / opens[i], want.copy()
        value[i] = shares @ closes[i]
    return value


def worst_drop(value):
    path = np.r_[1000.0, value]
    return 100 * (1 - (path / np.maximum.accumulate(path)).min())


def rebuild_tqqq(ndx, qqq_open, qqq_close, real_open, real_close, tbill, days, launch):
    """TQQQ did not exist before February 2010. Make it from three times the daily
    Nasdaq-100 move less a drag for fees and borrowing, fitted to the real fund since."""
    gap = np.r_[1, np.diff(days.to_numpy()).astype("timedelta64[D]").astype(int)] / 365
    move = np.r_[0, ndx[1:] / ndx[:-1] - 1]
    real = np.r_[0, real_close[1:] / real_close[:-1] - 1]
    j = np.arange(launch + 1, len(days))
    month = days[j].to_period("M")
    actual = pd.Series(np.log1p(real[j]), index=month).groupby(level=0).sum().to_numpy()
    fee, borrow = 0.0, 2.0
    for _ in range(12):
        x = 3 * move[j] - fee * gap[j] - borrow * tbill[j] * gap[j]
        parts = pd.DataFrame({"growth": np.log1p(x), "a": gap[j] / (1 + x), "b": tbill[j] * gap[j] / (1 + x)},
                             index=month).groupby(level=0).sum()
        step = np.linalg.lstsq(parts[["a", "b"]].to_numpy(), parts.growth.to_numpy() - actual, rcond=None)[0]
        fee, borrow = fee + step[0], borrow + step[1]
    made = 3 * move - fee * gap - borrow * tbill * gap
    made[0] = 0
    close = np.cumprod(1 + made)
    close *= real_close[launch] / close[launch]
    open_ = np.r_[close[0], close[:-1] * (1 + 3 * (qqq_open[1:] / qqq_close[:-1] - 1))]
    close[launch:], open_[launch:] = real_close[launch:], real_open[launch:]
    return open_, close, np.corrcoef(made[j], real[j])[0, 1]


if __name__ == "__main__":
    qqq, tqqq, sgov, ndx = (yahoo(n, s) for n, s in (("QQQ", "QQQ"), ("TQQQ", "TQQQ"), ("SGOV", "SGOV"), ("NDX", "%5ENDX")))
    days = ndx.index[ndx.index <= END]
    vix = pd.read_csv(fetch("VIX.csv", CBOE), index_col="DATE", parse_dates=True).CLOSE.reindex(days).to_numpy(float)
    bills = pd.read_csv(Path(__file__).resolve().parent / "tbill.csv", index_col=0, parse_dates=True).rate
    bills = bills.reindex(days.to_period("M").to_timestamp()).ffill().to_numpy(float) / 100
    index = ndx.close.reindex(days).to_numpy()
    where = lambda d: int(np.searchsorted(days.to_numpy(), np.datetime64(d)))
    born, launch = where("1999-03-10"), where("2010-02-11")
    qo, qc = qqq.open.reindex(days).to_numpy().copy(), qqq.close.reindex(days).to_numpy().copy()
    qc[:born] = index[:born] * qc[born] / index[born]   # only used to know the earlier highs
    qo[:born] = qc[:born]
    to, tc, match = rebuild_tqqq(index, qo, qc, tqqq.open.reindex(days).to_numpy(),
                                 tqqq.close.reindex(days).to_numpy(), bills, days, launch)
    so, sc = (np.nan_to_num(sgov[k].reindex(days).to_numpy(), nan=1.0) for k in ("open", "close"))
    has_fund = np.asarray(days >= "2020-06-01")
    opens = np.column_stack([qo, to, so, np.ones(len(days))])
    closes = np.column_stack([qc, tc, sc, np.ones(len(days))])

    def test(first, last, check_day=0):
        a = where(first)
        n = int(np.searchsorted(days.to_numpy(), np.datetime64(last), "right")) - a
        share, hide = choose(days, qc, index, vix, a, n, check_day)
        w = np.zeros((n, 4))
        w[:, 1], w[:, 0] = share, 1 - share
        w[hide] = 0
        fund = np.r_[has_fund[a + 1:a + n], True]
        w[hide & fund, 2], w[hide & ~fund, 3] = 1, 1
        o, c = opens[a:a + n], closes[a:a + n]
        return run(o, c, w), 1000 * c[:, 0] / o[0, 0]

    print(f"\nRebuilt TQQQ matches the real fund's daily moves with correlation {match:.4f}")
    print("$1,000 invested, prices only, no dividends or tax\n")
    for name, first, last in (("His test, Feb 2010 to Dec 2026", "2010-02-11", END),
                              ("Years before it, Mar 1999 to Feb 2010", "1999-03-10", "2010-02-10")):
        rule, hold = test(first, last)
        print(f"{name:38s} the rule ${rule[-1]:>6,.0f} (worst drop {worst_drop(rule):.0f}%)   "
              f"holding QQQ ${hold[-1]:>6,.0f} (worst drop {worst_drop(hold):.0f}%)")
    late, _ = test("2010-02-11", END, check_day=1)
    print(f"\nHis test again, weekly check on the second trading day instead of the first: ${late[-1]:,.0f}")
    print("The post reports $46,050 for the rule and $15,754 for QQQ.")
