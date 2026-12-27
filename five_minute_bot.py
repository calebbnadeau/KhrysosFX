"""Tests a popular Polymarket bot on real trades: the "95 cent sniper" for 5-minute
bitcoin up/down markets, shown on screen by Moon Dev.

    https://x.com/moondevonyt/status/2136794172971790646

The rule: in the last minute, once one side is worth 95 cents or more, wait with a buy
order at 95 cents. A win pays 5 cents, a loss costs 95, so it must win 95% of the time.
His latest version only trades when bitcoin's lead is small next to its recent swings.

This downloads public trades and prices and replays the rule. It cannot place orders.
Needs numpy. One day is 288 markets and takes about 20 seconds.

    python five_minute_bot.py                       7 days, 19 to 25 December 2026
    python five_minute_bot.py 2026-12-01 2026-12-03
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import numpy as np

MARKETS = "https://gamma-api.polymarket.com/markets?closed=true&limit=100&"
TRADES = "https://data-api.polymarket.com/v2/trades?limit=1000&condition="
BARS = "https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=1000&startTime="
PRICE = 0.95            # the most the bot will pay
SMALL_LEAD = 1.5        # lead divided by the average one-minute range


def get(url):
    for wait in (1, 2, 4, 8, 16):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return json.loads(urllib.request.urlopen(request, timeout=30).read())
        except Exception as problem:
            error = problem
            time.sleep(wait)
    raise SystemExit(f"Could not download {url[:80]}: {error}")


def bitcoin(start, end):
    """One-minute bars: {minute: (open, high, low, close)}"""
    bars = {}
    while start < end:
        for row in get(BARS + str(start * 1000)):
            bars[row[0] // 1000] = tuple(float(x) for x in row[1:5])
        start += 1000 * 60
    return bars


def markets(starts):
    query = "&".join(f"slug=btc-updown-5m-{s}" for s in starts)
    found = {}
    for m in get(MARKETS + query):
        prices = dict(zip(json.loads(m["outcomes"]), map(float, json.loads(m["outcomePrices"]))))
        found[int(m["slug"].split("-")[-1])] = (m["conditionId"], "Up" if prices["Up"] == 1 else "Down")
    return found


def last_minute(start, condition):
    """Trades from 230 seconds in, oldest first: (second, buyer took it, side, price)"""
    trades, cursor = [], ""
    while True:
        page = get(TRADES + condition + cursor)
        for t in page["data"]:
            trades.append((t["timestamp"] - start, t["side"] == "BUY", t["outcome"], t["price"]))
        after = page["pagination"].get("next_cursor")
        if not after or not page["data"] or trades[-1][0] < 230:
            return [t for t in reversed(trades) if t[0] >= 230]
        cursor = "&cursor=" + urllib.parse.quote(after)


def replay(trades, strict):
    """Returns (side the bot backed, price paid or None if the order never filled)."""
    # Someone buying Down at 5 cents is the same trade as someone selling Up at 95
    both = {side: [(s, bought if o == side else not bought, p if o == side else 1 - p)
                   for s, bought, o, p in trades] for side in ("Up", "Down")}
    first = {side: next((s for s, _, p in both[side] if 240 <= s <= 294 and p >= PRICE - 1e-9), None) for side in both}
    ready = [(s, side) for side, s in first.items() if s is not None]
    if not ready:
        return None
    began, side = min(ready, key=lambda x: x[0])
    sales = [p for s, bought, p in both[side] if not bought and began - 10 <= s <= began]
    order = min(PRICE, sales[-1]) if sales else PRICE
    weak_since = None
    for second, bought, price in both[side]:
        if second <= began or second > 295:
            continue
        pulled = weak_since is not None and second - weak_since >= 4   # the bot needs a few seconds to cancel
        if price >= PRICE - 1e-9:
            weak_since = None
        elif bought and weak_since is None:
            weak_since = second
        if bought:
            continue
        if not pulled and (price < order - 1e-9 if strict else price <= order + 1e-9):
            return side, order
        order = min(PRICE, price)
    return side, None


if __name__ == "__main__":
    days = sys.argv[1:3] if len(sys.argv) > 2 else ["2026-12-19", "2026-12-25"]
    first, last = (datetime.fromisoformat(d).replace(tzinfo=timezone.utc) for d in days)
    begin, finish = int(first.timestamp()), int((last + timedelta(days=1)).timestamp())
    starts = list(range(begin, finish, 300))
    print(f"{len(starts):,} markets, {days[0]} to {days[1]} (UTC)", flush=True)
    bars = bitcoin(begin, finish)
    with ThreadPoolExecutor(8) as pool:
        found = {}
        for part in pool.map(markets, [starts[i:i + 20] for i in range(0, len(starts), 20)]):
            found.update(part)
        starts = [s for s in starts if s in found and all(s + 60 * k in bars for k in range(4))]
        trades = dict(zip(starts, pool.map(lambda s: last_minute(s, found[s][0]), starts)))

    lead = {}
    for s in starts:
        b = [bars[s + 60 * k] for k in range(4)]
        swing = np.mean([high - low for _, high, low, _ in b])
        lead[s] = abs(b[3][3] - b[0][0]) / swing if swing else 99
    for name, chosen in (("Small lead, his latest version", [s for s in starts if lead[s] < SMALL_LEAD]),
                         ("Big lead, his earlier version", [s for s in starts if lead[s] >= SMALL_LEAD])):
        print(f"\n{name}: {len(chosen):,} markets")
        for label, strict in (("generous fills", False), ("strict fills", True)):
            seen = [(found[s][1], replay(trades[s], strict)) for s in chosen]
            seen = [(winner, r[0], r[1]) for winner, r in seen if r]
            filled = [(winner == side, paid) for winner, side, paid in seen if paid is not None]
            missed = [winner == side for winner, side, paid in seen if paid is None]
            if not filled:
                print(f"  {label}: no orders filled")
                continue
            profit = np.array([won - paid for won, paid in filled])
            losers = sum(not won for won, _ in filled)
            print(f"  {label:14s} filled {len(filled):5,} of {len(seen):5,} | won {100 * np.mean([w for w, _ in filled]):.1f}%, "
                  f"needed {100 * np.mean([p for _, p in filled]):.1f}% | {100 * profit.mean():+.2f} cents a share | "
                  f"losers it was filled on: {losers} of {losers + sum(not m for m in missed)}")
