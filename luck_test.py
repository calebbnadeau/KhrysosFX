"""Can 2,000 strategies look brilliant on prices that are pure noise? Yes.

Makes fake random prices, tries 2,000 simple rules on the first seven years, and shows
how the best one does on three years it never saw. Then hides a small real edge in the
prices and compares searching 2,000 ideas with searching 20.

The experiment comes from @imryven: https://x.com/imryven/status/2136170259040133551
This is our own version of it. Needs numpy. No network.

    python luck_test.py          20 fake markets, quick
    python luck_test.py --full   100 fake markets, matches the numbers in RESULTS.md
"""
import sys
from statistics import NormalDist
import numpy as np

NORMAL = NormalDist()
DAYS = 2520                 # ten years of trading days
BUILD = int(DAYS * 0.7)     # the first 70% picks the winner, the rest is unseen
COST = 0.0002               # 0.02% each time the position changes


def fake_prices(seed, edge):
    """Random daily moves. edge > 0 lets a little of yesterday's move carry into today."""
    noise = np.random.default_rng(seed).normal(0, 0.012, DAYS)
    move = np.zeros(DAYS)
    for t in range(DAYS):
        move[t] = noise[t] + (edge * move[t - 1] if t else 0)
    return 100 * np.cumprod(1 + move)


# 400 momentum rules and 1,600 moving-average crosses, each both ways round
RULES = [("momentum", n, side) for n in range(1, 201) for side in (1, -1)]
RULES += [("cross", fast, slow, side) for fast in range(2, 42, 2)
          for slow in range(45, 245, 5) for side in (1, -1)]


def daily_results(close):
    """One row per rule: its daily return after costs, trading the day after the signal."""
    total = np.r_[0, np.cumsum(close)]
    lengths = {r[1] for r in RULES if r[0] == "cross"} | {r[2] for r in RULES if r[0] == "cross"}
    average = {k: np.r_[np.full(k - 1, np.nan), (total[k:] - total[:-k]) / k] for k in lengths}
    position = np.zeros((len(RULES), DAYS))
    for i, r in enumerate(RULES):
        if r[0] == "momentum":
            signal = r[2] * np.sign(np.r_[np.full(r[1], np.nan), close[r[1]:] - close[:-r[1]]])
        else:
            gap = average[r[1]] - average[r[2]]
            signal = r[3] * np.sign(np.where(np.abs(gap) < 1e-12 * close, 0, gap))
        position[i, 1:] = np.nan_to_num(signal[:-1])
    move = np.r_[0, close[1:] / close[:-1] - 1]
    changes = np.abs(np.diff(position, axis=1, prepend=position[:, :1]))
    return position * move - changes * COST


def quality(x):
    """Average daily return divided by its spread."""
    return x.mean(-1) / np.maximum(x.std(-1), 1e-12)


def luck_bar(tries, days):
    """The best quality pure luck should reach after this many tries."""
    g = 0.5772156649
    z = (1 - g) * NORMAL.inv_cdf(1 - 1 / tries) + g * NORMAL.inv_cdf(1 - 1 / (tries * np.e))
    return z / days ** 0.5


def confidence(x, bar):
    """Chance the true quality beats the luck bar (Bailey and Lopez de Prado, 2014)."""
    q, d = x.mean() / x.std(), x - x.mean()
    skew, kurt = (d ** 3).mean() / x.std() ** 3, (d ** 4).mean() / x.std() ** 4
    return NORMAL.cdf((q - bar) * (len(x) - 1) ** 0.5 / (1 - skew * q + (kurt - 1) / 4 * q * q) ** 0.5)


if __name__ == "__main__":
    markets = 100 if "--full" in sys.argv else 20
    print(f"{len(RULES):,} rules on {markets} fake markets per line\n")
    for edge in (0.0, 0.05, 0.10, 0.15):
        money, unseen, found_many, found_few = [], [], 0, 0
        for seed in range(markets):
            r = daily_results(fake_prices(seed, edge))
            q = quality(r[:, :BUILD])
            best = int(np.argmax(q))
            money.append(10000 * np.prod(1 + r[best, :BUILD]))
            unseen.append(quality(r[best, BUILD:]) * 252 ** 0.5)
            found_many += confidence(r[best, :BUILD], luck_bar(2000, BUILD)) > 0.95
            best = int(np.argmax(q[:20]))       # a short list: 1 to 10 day momentum, both ways
            found_few += confidence(r[best, :BUILD], luck_bar(20, BUILD)) > 0.95
        name = "nothing to find" if edge == 0 else f"hidden edge {edge:.2f}"
        print(f"{name:17s} best of 2,000 turns $10,000 into ${np.median(money):>7,.0f}, then scores "
              f"{np.median(unseen):+.2f} on unseen years | edge confirmed: {100 * found_many / markets:.0f}% "
              f"with 2,000 ideas, {100 * found_few / markets:.0f}% with 20", flush=True)
