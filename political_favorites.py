"""Buys political favourites on Polymarket with 100+ days left, the way a viral post suggests,
and checks whether it paid.

    https://x.com/goatyishere/status/2136789958253785428

The post builds on a real paper (Page and Clemen, 2013): long before an event, favourites tend
to be a little too cheap. The rule: on the 1st of each month, buy every side priced 50 to 95
cents that has more than 100 days to go, once, and hold it until the market settles.

The listed price is often the middle of a wide gap that nobody can buy at. So in markets under
$250,000 this pays what somebody really paid in the next 14 days, or skips the bet. In bigger
markets it pays the listed price plus 1 cent. Every bet pays the 5% election taker fee.

Uses free public data and cannot place orders. Needs numpy and pandas.

    python political_favorites.py              markets due to end in 2026, about 6 minutes
    python political_favorites.py 2021 2026    everything we tested, about 9 minutes
"""
import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

MARKETS = "https://gamma-api.polymarket.com/markets/keyset?"
PRICES = "https://data-api.polymarket.com/v2/prices-history?"
TRADES = "https://data-api.polymarket.com/v2/trades?"
LAST_END = pd.Timestamp("2026-11-30 23:59:59", tz="UTC")
TODAY = pd.Timestamp("2026-12-27", tz="UTC")        # value anything still open here
DAY = pd.Timedelta(days=1)
turn, clock = threading.Lock(), [0.0]


def get(url, **query):
    """Download one page, at no more than 20 requests a second."""
    for wait in (1, 2, 4, 8, 16, 32):
        with turn:
            clock[0] = max(clock[0] + 0.05, time.time())
            pause = clock[0] - time.time()
        time.sleep(max(pause, 0))
        try:
            request = urllib.request.Request(url + urllib.parse.urlencode(query), headers={"User-Agent": "Mozilla/5.0"})
            return json.loads(urllib.request.urlopen(request, timeout=60).read())
        except (urllib.error.URLError, TimeoutError, ConnectionError) as problem:
            error = problem
            time.sleep(wait)
    raise SystemExit(f"Could not download {url}: {error}")


def pages(url, key, **query):
    while True:
        page = get(url, **query)
        yield from page[key]
        after = page.get("next_cursor") or page.get("pagination", {}).get("next_cursor")
        if not after or not page[key]:
            return
        query["after_cursor" if key == "markets" else "cursor"] = after


def listed(window):
    """Political markets due to end in one month, settled or not."""
    month, closed = window
    until = min(month + pd.offsets.MonthEnd(0) + pd.Timedelta("23:59:59"), LAST_END)
    found = []
    for m in pages(MARKETS, "markets", tag_id=2, limit=100, closed=closed, volume_num_min=1000,
                   end_date_min=month.strftime("%Y-%m-%dT%H:%M:%SZ"), end_date_max=until.strftime("%Y-%m-%dT%H:%M:%SZ")):
        tokens, final = json.loads(m.get("clobTokenIds") or "[]"), json.loads(m.get("outcomePrices") or "[]")
        if len(tokens) == 2 and len(final) == 2 and m.get("endDate"):
            found.append({"id": m["id"], "condition": m["conditionId"], "first": tokens[0], "second": tokens[1],
                          "race": m["events"][0]["slug"] if m.get("events") else m["id"], "volume": float(m.get("volumeNum") or 0),
                          "made": min(filter(None, (m.get("startDate"), m.get("createdAt"), m["endDate"]))), "end": m["endDate"],
                          "settled": m.get("closedTime") if m.get("closed") else None, "final": float(final[0])})
    return found


def first_bet(m):
    """The first month this market fits the rule: (date, side, listed price, last known price)."""
    points = list(pages(PRICES, "data", token_id=m.first, interval="max", limit=10000))
    if len(points) < 4:
        return None
    price = pd.Series([p["price"] for p in points], pd.to_datetime([p["timestamp"] for p in points], unit="s", utc=True)).sort_index()
    opens = pd.date_range(price.index[0].normalize(), m.end, freq="MS")
    for month in opens:
        if m.end - month <= 100 * DAY:
            return None
        if month - price.index[0] < 7 * DAY or (pd.notna(m.settled) and month >= m.settled - DAY / 2):
            continue
        recent = price[(price.index > month - 14 * DAY) & (price.index <= month - DAY / 2)]
        if len(recent) < 2 or recent.nunique() == 1:                       # nobody is trading it
            continue
        now = recent.iloc[-1]
        if 0.50 < max(now, 1 - now) <= 0.95:
            return month, "first" if now > 0.5 else "second", max(now, 1 - now), price.iloc[-1]
    return None


def really_paid(m):
    """What the next buyer of the favourite paid within 14 days: (date, price)."""
    if m.volume >= 250_000:
        return m.month, min(m.listed + 0.01, 0.995)
    best = None
    for t in pages(TRADES, "data", condition=m.condition, limit=1000):
        when = pd.Timestamp(t["timestamp"], unit="s", tz="UTC")
        if when <= m.month:
            break                                                          # newest first, so we are done
        ours = t["token_id"] == m[m.side]
        # Someone selling the other side at 20 cents hits the same order as buying ours at 80
        if when <= m.month + 14 * DAY and ours == (t["side"] == "BUY"):
            price = t["price"] if ours else round(1 - t["price"], 4)
            if best is None or (when, price) < best:
                best = (when, price)
    return best if best and 0.50 < best[1] <= 0.95 else None


def t_value(x, groups):
    """How far the average sits from luck when bets in the same group win or lose together."""
    total = (x - x.mean()).groupby(np.asarray(groups)).sum()
    count = len(total)
    return x.mean() * len(x) / np.sqrt((total ** 2).sum() * count / (count - 1)) if count > 2 else np.nan


def report(name, b):
    extra = b["profit"] - b["bills"]
    t = min(t_value(extra, b["race"]), t_value(extra, b["end"].dt.strftime("%Y-%m")), key=abs)
    print(f"{name}\n  {len(b):,} bets, paid {100 * b['paid'].mean():.1f} cents on average, won {100 * b['won'].mean():.1f}%"
          f"\n  profit after the fee {100 * b['profit'].mean():+.2f}% in {b['days'].mean():.0f} days"
          f"\n  Treasury bills paid {100 * b['bills'].mean():.2f}% over the same days, so {100 * extra.mean():+.2f}% against them (t {t:+.2f})\n")


if __name__ == "__main__":
    years = [int(y) for y in sys.argv[1:3]] if len(sys.argv) > 2 else [2026, 2026]
    folder = Path(__file__).resolve().parent
    saved = folder / "data" / f"political_favorites_{years[0]}_{years[1]}.pkl"
    if saved.exists():
        bets, names = pd.read_pickle(saved)
    else:
        months = [m for m in pd.date_range(f"{years[0]}-01-01", f"{years[1]}-12-01", freq="MS", tz="UTC") if m < LAST_END]
        with ThreadPoolExecutor(12) as pool:
            table = pd.DataFrame([m for part in pool.map(listed, [(m, c) for m in months for c in ("true", "false")]) for m in part])
            table = table.drop_duplicates("id")
            names = table.groupby("race").size()
            for column in ("made", "end", "settled"):
                table[column] = pd.to_datetime(table[column], utc=True, format="ISO8601")
            long = table[table["end"] - table["made"] > 107 * DAY]
            print(f"{len(table):,} political markets, {len(long):,} of them listed more than 107 days ahead", flush=True)
            found = list(pool.map(first_bet, long.itertuples()))
            bets = long[[f is not None for f in found]].copy()
            bets[["month", "side", "listed", "latest"]] = [f for f in found if f]
            print(f"{len(bets):,} fit the rule at some point. Looking up what buyers really paid", flush=True)
            paid = list(pool.map(really_paid, [row for _, row in bets.iterrows()]))
        bets = bets[[p is not None for p in paid]].copy()
        bets[["bought", "paid"]] = [p for p in paid if p]
        saved.parent.mkdir(exist_ok=True)
        pd.to_pickle((bets, names), saved)

    over = bets["settled"].notna()
    first = np.where(over, (bets["final"] * 2).round() / 2, bets["latest"]).astype(float)      # some markets settle at 50 cents
    bets["won"] = np.where(bets["side"] == "first", first, 1 - first)
    leaves = bets["settled"].fillna(TODAY)
    bets = bets[(leaves > bets["bought"])].copy()
    bets["days"] = ((leaves[bets.index] - bets["bought"]) / DAY).clip(lower=1)
    cost = bets["paid"] + 0.05 * bets["paid"] * (1 - bets["paid"])
    bets["profit"] = bets["won"] / cost - 1
    bill = pd.read_csv(folder / "tbill.csv", index_col=0, parse_dates=True).iloc[:, 0].dropna()
    bets["bills"] = bill.reindex(bets["month"].dt.tz_localize(None), method="ffill").to_numpy() / 100 * bets["days"] / 365

    print()
    report("All favourites", bets)
    report("NO on one name in a race of three or more, the kind of bet in the post", bets[(bets["side"] == "second") & (bets["race"].map(names) >= 3)])
    a_year = bets["profit"].sum() / (bets["days"].sum() / 365)
    if a_year > 0:
        print(f"That is {100 * a_year:.1f}% a year. Making $300 a day at that rate would tie up ${300 * 365 / a_year:,.0f}.")
