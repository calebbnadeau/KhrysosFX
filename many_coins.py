"""Ranks 84 coins every Monday on four signals and holds the best fifth for a week.

A viral post says an AI bot scanning 84 markets can turn $50 into $20,000 overnight:

    https://x.com/cryptonobler/status/2137088345276657738

The post never gives its rules, so this cannot test that bot. It tests the idea behind it:
score every coin on several signals, average the scores, buy the best. The rules are ours.

It downloads free daily prices from Binance, including coins that have since died, because
leaving those out makes any coin strategy look better than it was. It cannot place orders.
Needs numpy and pandas. A few minutes the first time, then it reuses the file saved in ./data.

    python many_coins.py
"""
import json
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

API = "https://data-api.binance.vision/api/v3/"
SAVED = Path(__file__).resolve().parent / "data" / "coins.pkl"
START, END = "2020-08-03", "2026-12-14"     # first and last Monday we buy
COINS, BEST = 84, 17                        # coins ranked, coins held
NOT_COINS = set("""USDC BUSD TUSD USDP PAX DAI FDUSD USDS USDSB SUSD UST USTC USD1 USDE XUSD BFUSD
RLUSD USDD GUSD PYUSD VAI U AEUR EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR IDRT BIDR BKRW BVND ARS
COP CZK JPY MXN PLN RON KRW PAXG XAUT WBTC WBETH BETH BNSOL STETH WSTETH CBBTC""".split())
REAL_NAMES = {"JUP", "SYRUP", "SUP", "PUP", "UP"}      # end in UP but are not leveraged tokens


def get(path, **query):
    url = API + path + "?" + urllib.parse.urlencode(query)
    for wait in (1, 2, 4, 8, 16, 32):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return json.loads(urllib.request.urlopen(request, timeout=60).read())
        except Exception as problem:
            error = problem
            time.sleep(wait)
    raise SystemExit(f"Could not download {url}: {error}")


def history(symbol):
    rows, start = [], 0
    while True:
        page = get("klines", symbol=symbol, interval="1d", limit=1000, startTime=start)
        rows += page
        if len(page) < 1000:
            break
        start = page[-1][0] + 1
    table = pd.DataFrame([[r[0], r[1], r[4], r[7], r[8], r[10]] for r in rows],
                         columns=["day", "open", "close", "dollars", "trades", "bought"]).astype(float)
    table.index = pd.to_datetime(table.pop("day"), unit="ms")
    return symbol, table


def lives(symbol, table):
    """A coin that stops for days, or returns at a very different price, counts as a new coin."""
    stopped = table.index.to_series().diff() >= pd.Timedelta(days=3)
    jumped = np.log(table["open"] / table["close"].shift()).abs() > np.log(3)
    for number, part in table.groupby((stopped | jumped).cumsum()):
        if len(part) >= 100:
            yield f"{symbol} {number}", part


def download():
    if SAVED.exists():
        return pd.read_pickle(SAVED)
    names = [s["symbol"] for s in get("exchangeInfo", permissions="SPOT")["symbols"]
             if s["quoteAsset"] == "USDT" and s["baseAsset"] not in NOT_COINS
             and (s["baseAsset"] in REAL_NAMES or not re.search("(UP|DOWN|BULL|BEAR)$", s["baseAsset"]))]
    print(f"Downloading {len(names)} coins", flush=True)
    with ThreadPoolExecutor(12) as pool:
        parts = dict(p for symbol, table in pool.map(history, names) if len(table) for p in lives(symbol, table))
    data = {column: pd.DataFrame({name: part[column] for name, part in parts.items()}).asfreq("D")
            for column in ("open", "close", "dollars", "trades", "bought")}
    SAVED.parent.mkdir(exist_ok=True)
    pd.to_pickle(data, SAVED)
    return data


def weekly(d):
    """For each Monday, the 84 most traded coins with their scores and the week that followed."""
    def total(column, days):
        return d[column].rolling(days, min_periods=1).sum().shift()        # up to Sunday night
    size7, size60 = total("dollars", 7) / total("trades", 7), total("dollars", 60) / total("trades", 60)
    signals = {
        "momentum": d["close"].shift() / d["close"].shift(22) - 1,
        "buyers": total("bought", 7) / total("dollars", 7) - total("bought", 60) / total("dollars", 60),
        "big trades": size7 / size60,
        "activity": total("dollars", 7) / 7 / (total("dollars", 60) / 60),
    }
    traded = d["dollars"].rolling(30, min_periods=1).median().shift()
    known = d["close"].shift().notna() & d["close"].shift(90).notna() & d["open"].notna()
    end = d["open"].shift(-7).fillna(d["close"].ffill().shift(-6))         # a coin that dies is sold at its last price
    week = end / d["open"] - 1
    for monday in pd.date_range(START, END, freq="7D"):
        top = traded.loc[monday][known.loc[monday]].nlargest(COINS).index
        table = pd.DataFrame({name: s.loc[monday, top] for name, s in signals.items()}).fillna(0)
        ranks = table.rank()
        yield monday, pd.DataFrame({"week": week.loc[monday, top], "rising": table["momentum"] > 0,
                                    "momentum": ranks["momentum"], "router": ranks.mean(axis=1)})


def simulate(weeks, choose, cost):
    held, results = pd.Series(dtype=float), []
    for _, table in weeks:
        target = choose(table)
        swapped = target.sub(held, fill_value=0).abs().sum()
        gain = (target * table["week"]).sum()
        results.append(gain - cost * swapped)
        held = target * (1 + table["week"]) / (1 + gain)
    return np.array(results)


def best(column):
    def choose(table):
        winners = table[column].nlargest(BEST).index
        return pd.Series(1 / BEST, winners).reindex(table.index, fill_value=0.0)
    return choose


def t_value(x, lags=4):
    e = x - x.mean()
    spread = e @ e + sum(2 * (1 - k / (lags + 1)) * (e[k:] @ e[:-k]) for k in range(1, lags + 1))
    return x.mean() * len(x) / np.sqrt(spread)


def worst_drop(x):
    balance = np.r_[1, np.cumprod(1 + x)]
    return 100 * (1 - balance / np.maximum.accumulate(balance)).max()


if __name__ == "__main__":
    data = download()
    dead = (data["close"].apply(pd.Series.last_valid_index) < "2026-12-01").sum()
    print(f"{data['close'].shape[1]} coins with 100 days of prices, {dead} of them no longer trading")
    weeks = list(weekly(data))
    plans = {"Hold all 84": lambda t: pd.Series(1 / len(t), t.index),
             "Best 17 by momentum": best("momentum"),
             "Best 17 by all four signals": best("router"),
             "Hold each only while rising": lambda t: t["rising"] / len(t)}
    for cost in (0.0015, 0.0045):
        print(f"\n{len(weeks)} weeks, paying {100 * cost:.2f}% on everything traded")
        base = simulate(weeks, plans["Hold all 84"], cost)
        for name, choose in plans.items():
            x = simulate(weeks, choose, cost)
            extra = f" | against holding all: {100 * (x - base).mean():+.2f}% a week (t {t_value(x - base):+.2f})" if name.startswith("Best") else ""
            print(f"  {name:28s} $1 became ${np.prod(1 + x):5.2f}, worst drop {worst_drop(x):4.1f}%{extra}")
    bitcoin = data["open"][[c for c in data["open"] if c.startswith("BTCUSDT")][0]]
    x = bitcoin.loc[START:][::7][:len(weeks) + 1].pct_change().dropna().to_numpy()
    print(f"  {'Hold bitcoin':28s} $1 became ${np.prod(1 + x):5.2f}, worst drop {worst_drop(x):4.1f}%")

    # The impossible version: know tomorrow's best coin, every day, and never pay a fee
    traded = data["dollars"].rolling(30, min_periods=1).median().shift()
    known = data["close"].shift().notna() & data["close"].shift(29).notna()
    top = traded.where(known & data["close"].notna()).rank(axis=1, ascending=False) <= COINS
    day = (data["close"] / data["open"]).where(top).max(axis=1).loc[START:"2026-12-26"]
    grown = np.r_[0, np.log(day).cumsum()]
    needed = [np.searchsorted(grown, g + np.log(400)) - i for i, g in enumerate(grown[:-1]) if grown[-1] - g >= np.log(400)]
    print(f"\nPicking the single best coin of 84 every day, with perfect foresight and no leverage:"
          f"\n  $50 became $20,000 after {np.median(needed):.0f} days in a typical stretch, {min(needed)} in the fastest one"
          f"\n  the best single day ever turned $50 into ${50 * day.max():.0f}")
