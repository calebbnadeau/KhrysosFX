"""What does a cheap "instant funded" prop account need before it pays you?

Simulates a trader with NO edge who stops for the day at +$55 or at a fixed loss, on a
$10,000 simulated account. The rules below are one firm's, read from its terms dated
1 November 2026. Change them to match any firm. Needs numpy. No network.

It assumes the firm always pays. That is the best case, not a promise.
"""
import numpy as np

SIZE = 10_000
MAX_LOSS = 500          # the account closes once it is down this much
DAY_LOSS = 300          # or if one day loses this much
GOOD_DAY = 50           # a day counts as profitable from here
BEST_DAY_SHARE = 0.15   # the best day may be at most this share of total profit
FIRST_DAYS, NEXT_DAYS = 5, 3        # profitable days needed for the first and later payouts
FIRST_WAIT, NEXT_WAIT = 7, 14       # calendar days to wait
PAYOUT_SHARE, YOUR_SPLIT = 0.5, 0.8 # half the profit per request, you keep 80% of it
MAX_REQUEST, FEE = 2500, 39
DAYS = 250


def one_year(rng, stop, cost_share):
    """One trader, one year. Returns dollars collected."""
    cost = cost_share * stop
    target = 55 + cost                  # so a winning day nets $55
    chance = stop / (stop + target)     # exactly fair odds before costs
    profit = best = paid = 0.0
    good, last = 0, None
    for d in range(DAYS):
        day = int(d * 7 / 5)
        won = rng.random() < chance
        result = 55.0 if won else -stop - cost
        peak = 55.0 if won else rng.random() * 33
        if result <= -DAY_LOSS:
            break
        profit += result
        if profit <= -MAX_LOSS:
            break
        best = max(best, peak)
        good += result >= GOOD_DAY
        waited = day >= FIRST_WAIT if last is None else day - last >= NEXT_WAIT
        enough = good >= (FIRST_DAYS if last is None else NEXT_DAYS)
        if waited and enough and profit > 0 and best <= BEST_DAY_SHARE * profit + 1e-9:
            take = min(PAYOUT_SHARE * profit, MAX_REQUEST)
            profit -= take
            paid += YOUR_SPLIT * take
            last, good, best = day, 0, 0.0
    return paid


if __name__ == "__main__":
    print(f"Best-day rule of {BEST_DAY_SHARE:.0%}: at least {int(np.ceil(1 / BEST_DAY_SHARE))} winning days before any payout.")
    print(f"Fee ${FEE}. Results over one year, 5,000 simulated traders per line:\n")
    for cost_share in (0.05, 0.10):
        for stop in (50, 100, 150):
            rng = np.random.default_rng(39)
            r = np.array([one_year(rng, stop, cost_share) for _ in range(5000)])
            print(f"loses ${stop:<3d} on a bad day, costs {cost_share:.0%} of risk | paid at least once: {100 * (r > 0).mean():3.0f}% "
                  f"| average collected ${r.mean():4.0f} | typical ${np.median(r):.0f}")
    print("\nThe average hides the split: most accounts collect nothing.")
