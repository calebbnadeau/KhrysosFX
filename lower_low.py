"""Tests "buy the lower low", a supply and demand method taught on TikTok, on the S&P 500.

    https://www.tiktok.com/@domisliifee/video/7723681082721258765

The rule, read from the trades shown on his screen:

1. The 4-hour chart is in an uptrend: the last swing high or low that price closed beyond was a high.
2. On the 5-minute chart, price makes a lower low. That candle, from low to high, is the zone.
3. A later candle closes above the zone, then price comes back down and touches it.
4. Buy when price breaks the high of the previous candle.
5. The stop goes just under the zone and the target is 1.5 times the risk, so 40% of the trades
   have to win just to break even.

Uses free one-minute prices from histdata.com, about 2 to 4 MB a year, and cannot place orders.
Needs numpy and pandas.

    python lower_low.py              2020 to now, about 2 minutes the first time
    python lower_low.py 2010 2019    the ten years before that
"""
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd

PAGE = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/spxusd/"
SPREAD = 0.5            # points, a typical gap between the buying and selling price
UNDER = 0.00034         # how far the stop sits under the zone, the average of the trades on screen
NEAR = 0.0001           # he counts a near miss as a touch, so we do too
REWARD = 1.5
HOUR = pd.Timedelta(hours=1)


def download(period, folder):
    """One year ("2024") or one month ("2026/11") of one-minute prices, in New York time."""
    file = folder / f"spxusd-{period.replace('/', '-')}.zip"
    if not file.exists():
        browser = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        browser.addheaders = [("User-Agent", "Mozilla/5.0"), ("Referer", PAGE + period)]
        for wait in (2, 5, 10):
            try:
                page = browser.open(PAGE + period, timeout=60).read().decode("utf8", "replace")
                form = dict(re.findall(r'<input[^>]*name="(\w+)"[^>]*value="([^"]*)"', page))
                content = browser.open("https://www.histdata.com/get.php", urllib.parse.urlencode(form).encode(), timeout=120).read()
                if content[:2] == b"PK":
                    file.write_bytes(content)
                    break
            except OSError:
                pass
            time.sleep(wait)
        else:
            return None                                                   # not published yet
    with zipfile.ZipFile(file) as pack:
        name = next(n for n in pack.namelist() if n.lower().endswith(".csv"))
        table = pd.read_csv(pack.open(name), sep=";", header=None, usecols=range(5), names=["time", "open", "high", "low", "close"])
    table.index = pd.to_datetime(table.pop("time"), format="%Y%m%d %H%M%S")
    return table


def candles(minute, size, starts=pd.Timedelta(0)):
    """Join one-minute prices into bigger candles."""
    return minute.groupby((minute.index - starts).floor(size) + starts).agg({"open": "first", "high": "max", "low": "min", "close": "last"})


def turning_points(c, n):
    """Candles that stand out from the n on each side. Nobody can know until n candles later."""
    def beyond(x):
        return (x > x[::-1].rolling(n).max()[::-1].shift(-1)) & (x >= x.rolling(n).max().shift(1))
    return beyond(c["high"]).to_numpy(), beyond(-c["low"]).to_numpy()


def uptrend(c, n=7):
    """True after each 4-hour candle if the last broken level was a swing high."""
    top, bottom = turning_points(c, n)
    high, low, close = (c[k].to_numpy() for k in ("high", "low", "close"))
    ceiling, floor, up, answer = np.inf, -np.inf, False, []
    for i in range(len(c)):
        if i >= n and top[i - n]:
            ceiling = high[i - n]
        if i >= n and bottom[i - n]:
            floor = low[i - n]
        if close[i] > ceiling:
            up, ceiling = True, np.inf
        if close[i] < floor:
            up, floor = False, -np.inf
        answer.append(up)
    return np.array(answer)


def last_swing_low(c, n=4):
    """The newest swing low known when each 5-minute candle closes, drawn like the indicator does."""
    top, bottom = turning_points(c, n)
    high, low = c["high"].to_numpy(), c["low"].to_numpy()
    kind, price, newest, answer = 0, 0.0, np.nan, []
    for i in range(len(c)):
        k = i - n
        if k >= 0 and top[k] and (kind == 0 or high[k] >= price):
            kind, price = 1, high[k]
        elif k >= 0 and bottom[k] and not top[k] and (kind == 0 or low[k] <= price):
            kind, price, newest = -1, low[k], low[k]
        answer.append(newest)
    return np.array(answer)


def leave(m, stop, target, low, high, first):
    """Follow a trade minute by minute. If one minute holds both prices, count the loss."""
    if low[m] <= stop:
        return m, stop
    m += 1
    while m < len(low):
        part = slice(m, m + 500)
        hit = np.flatnonzero((low[part] <= stop) | (high[part] >= target))
        if len(hit):
            m += hit[0]
            return (m, min(stop, first[m])) if low[m] <= stop else (m, max(target, first[m]))
        m += 500
    return len(low) - 1, None


def replay(minute, spread=None):
    """Every trade the rule takes, one at a time."""
    if spread is None:
        spread = np.full(len(minute), SPREAD)
    c = candles(minute, "5min")
    big = candles(minute, "4h", 18 * HOUR)                                 # these candles start at 6 PM New York
    known = pd.Series(uptrend(big), big.index).shift(1)                    # only finished candles count
    up = known.reindex((c.index - 18 * HOUR).floor("4h") + 18 * HOUR).to_numpy() == True  # noqa: E712
    day = (c.index + 7 * HOUR).normalize().to_numpy()                      # a new day starts at 5 PM New York
    swing = last_swing_low(c)
    begin = minute.index.searchsorted(c.index)
    end = np.append(begin[1:], len(minute))
    m_open, m_high, m_low = (minute[k].to_numpy() for k in ("open", "high", "low"))
    high, low, close = (c[k].to_numpy() for k in ("high", "low", "close"))
    waiting = zone = None                                                  # (candle, low, high)
    touched, sold, after, trades = False, -1, -1, []
    for i in range(10, len(c)):
        if day[i] != day[i - 1]:
            waiting, zone, touched = None, None, False
        free = sold < begin[i]
        if free and zone and zone[0] < after:                              # made before the last trade ended
            zone, touched = None, False
        if free and waiting and waiting[0] < after:
            waiting = None

        if zone and touched and free and up[i] and high[i] > high[i - 1]:
            m = begin[i] + int(np.argmax(m_high[begin[i]:end[i]] > high[i - 1]))
            if m == begin[i] or m_low[begin[i]:m].min() >= zone[1]:
                paid = max(high[i - 1], m_open[m]) + spread[m]
                stop = zone[1] - UNDER * m_open[m]
                risk = paid - stop
                sold, got = leave(m, stop, paid + REWARD * risk, m_low, m_high, m_open)
                if got is not None:
                    trades.append((minute.index[m], day[i], paid, stop, risk, (got - paid) / risk, minute.index[sold]))
                after = int(np.searchsorted(begin, sold, side="right")) - 1
            zone, touched = None, False

        if zone and low[i] < zone[1]:                                      # price fell through it
            zone, touched = None, False
        lowest = min(x[1] for x in (waiting, zone) if x) if waiting or zone else np.inf
        if low[i] < low[i - 4:i].min() and low[i] < swing[i] and low[i] < lowest:
            waiting = (i, low[i], high[i])
        elif waiting and close[i] > waiting[2]:
            zone, waiting, touched = waiting, None, False
        elif zone and sold < begin[i] and low[i] <= zone[2] + NEAR * close[i]:
            touched = True
    return pd.DataFrame(trades, columns=["bought", "day", "paid", "stop", "risk", "result", "sold"]), up, c


def random_buys(minute, trades, up, c, tries=10):
    """The same number of buys in the same uptrend, month and hour, but at a random minute."""
    rng = np.random.default_rng(1)
    good = np.repeat(up, np.diff(np.append(minute.index.searchsorted(c.index), len(minute))))
    stamp = minute.index.year * 10000 + minute.index.month * 100 + minute.index.hour
    pool = pd.Series(np.arange(len(minute))[good]).groupby(np.asarray(stamp)[good]).agg(list)
    m_open, m_high, m_low = (minute[k].to_numpy() for k in ("open", "high", "low"))
    results = []
    for t in trades.itertuples():
        for m in rng.choice(pool[t.bought.year * 10000 + t.bought.month * 100 + t.bought.hour], tries):
            paid = m_open[m] + SPREAD
            risk = t.risk / t.paid * paid
            _, got = leave(m, paid - risk, paid + REWARD * risk, m_low, m_high, m_open)
            if got is not None:
                results.append((got - paid) / risk)
    return np.array(results)


def t_value(x, day):
    """How far the average is from zero, counting trades from the same day together."""
    total = (x - x.mean()).groupby(np.asarray(day)).sum()
    return x.mean() * len(x) / np.sqrt((total ** 2).sum() * len(total) / (len(total) - 1))


if __name__ == "__main__":
    this_year = pd.Timestamp.now().year
    start, stop_year = (int(y) for y in sys.argv[1:3]) if len(sys.argv) > 2 else (2020, this_year)
    folder = Path(__file__).resolve().parent / "data"
    folder.mkdir(exist_ok=True)
    periods = [str(y) for y in range(start, min(stop_year, this_year - 1) + 1)]
    if stop_year >= this_year:
        periods += [f"{this_year}/{m}" for m in range(1, pd.Timestamp.now().month + 1)]
    parts = [download(p, folder) for p in periods]
    minute = pd.concat([p for p in parts if p is not None]).sort_index()
    minute = minute[~minute.index.duplicated()]
    trades, up, c = replay(minute)
    r = trades["result"]
    chance = random_buys(minute, trades, up, c)
    print(f"S&P 500, {minute.index[0]:%B %Y} to {minute.index[-1]:%B %Y}\n")
    print(f"Buying the lower low: {len(r):,} trades\n  won {100 * (r > 0).mean():.1f}%, needed 40%")
    print(f"  average result {r.mean():+.3f} times the risk after the spread (t {t_value(r, trades['day']):+.2f})")
    print(f"  risking $100 a trade, that adds up to {'-' if r.sum() < 0 else '+'}${abs(100 * r.sum()):,.0f}")
    print(f"  longest losing run: {max(len(g) for g in ''.join('L' if x < 0 else 'W' for x in r).split('W'))} trades\n")
    print(f"Random buys in the same uptrend, month and hour, same stop size\n  won {100 * (chance > 0).mean():.1f}%, average result {chance.mean():+.3f}\n")
    print(trades.assign(year=trades["bought"].dt.year).groupby("year")["result"].agg(trades="count", won=lambda x: round(100 * (x > 0).mean(), 1), average=lambda x: round(x.mean(), 3)).to_string())
