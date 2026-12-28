# KhrysosFX

Open research on gold, currencies, stock-index futures, crypto and prediction markets. We take strategies that people post, sell or publish, test them on past prices with real trading costs, and share what happened, including the failures.

**Research only.** Nothing here is a signal or advice. Nothing here trades real money, and no strategy in this repo has been proven profitable.

## What we found so far

Updated 28 December 2026. Full numbers are in [RESULTS.md](RESULTS.md).

| We tested | What happened |
|---|---|
| "Noise zone" day trading, from a 2024 paper | Faded on the S&P once the paper's data ended: +7.6% from May 2024 to 24 December 2026, against +47.5% for holding SPY. Nasdaq did better, but it depends on a few big days and on low costs |
| A viral QQQ "VIX rotation" | His $46,050 is real arithmetic. The same rules from 1999 to 2010 turned $1,000 into $696, against $841 for holding QQQ |
| Classic chart patterns on 15-minute charts | Won 47% to 53% of the time before costs. None made money after costs |
| Gold: news, interest rates, the dollar, fund flows | No direction rule passed. We could forecast how far gold will move, but not which way |
| Gold by day of the week, plus 550 "if this, then that" rules, buying and selling | No day stood apart from the others. Rules that did well early did no better later |
| Using a move-size forecast to skip or resize gold trades | The forecast works, but it did not improve the trades |
| Bitcoin 5 and 15-minute up/down markets | Patterns exist in the chart, but the market price already includes them |
| A "95 cent sniper" bot for those markets, shown on YouTube and X | Breaks even at best. Its order was filled on every loser but only 40% of the winners |
| A viral bot wallet that "never sells" | The profit is real. The post showed its best week, and copying it two seconds later costs nearly all of the edge |
| An "AI trading engine" post: $50 to $20,000 overnight | It gives no rules, so there is nothing to copy. Our version of the idea ranked 84 coins on four signals and turned $1 into $0.23 between 2020 and 2026. Bitcoin turned $1 into $4.19 |
| A post on making "$300 a day" by buying political favourites early on Polymarket | The bias is real but small. 2,562 bets made 1.0% each after fees in about six months. Treasury bills paid 2.1% |
| A TikTok "buy the lower low" method for the S&P 500 | 3,101 trades won 37.9% of the time and needed 40%. Buying at random in the same uptrend did about as well, and a second price feed lost too |
| A TikTok fair value gap entry, with bigger bets on better setups | Lost on gold and three currency pairs. Random bet sizes did as well or better 94.5% of the time |
| Copying the top crypto traders on Polymarket | Two of ten were consistent. One had stopped trading, and paying 1 cent more each way wipes out the other's profit |
| A list of 115 trading ideas | 55 failed, 22 were unclear and none is ready to trade |
| A small local AI model picking gold trades | No better than random picks |
| Billions of indicator combinations on gold and Nasdaq | We found a fault in our own search, fixed it and reran 12.6 billion rules. One gold rule survived. It times gold well in years it had never seen, but costs take [nearly all of the profit](RESULTS.md#5-very-large-searches) |

## Try it yourself

You need Python 3.10 or newer.

```
python audit.py                # checks the first release, nothing to install
pip install numpy pandas
python luck_test.py            # 2,000 strategies on random prices: watch luck look like skill
python vix_rotation.py         # rebuilds the viral strategy, then tests it on earlier years
python five_minute_bot.py      # replays the 95 cent bot on a week of real trades, about 2 minutes
python many_coins.py           # ranks 84 coins every week, a few minutes the first time
python political_favorites.py  # buys political favourites early, about 6 minutes
python lower_low.py            # the TikTok "lower low" method on S&P 500 prices, about 2 minutes
python instant_account.py      # what a cheap prop account needs before it pays you
```

`vix_rotation.py`, `five_minute_bot.py`, `many_coins.py`, `political_favorites.py` and `lower_low.py` download free public data. The others work offline. None of them can place an order.

## How we test

1. Write down the rule and the pass mark before looking at any result.
2. Charge the real spread plus a fee.
3. Judge on dates the idea was not built on.
4. Raise the bar for every extra idea tried.
5. Publish the failures.

## Files

| File | What it is |
|---|---|
| [RESULTS.md](RESULTS.md) | Every test so far, with numbers and our own mistakes |
| `luck_test.py`, `vix_rotation.py`, `instant_account.py`, `five_minute_bot.py`, `many_coins.py`, `political_favorites.py`, `lower_low.py` | Experiments you can run |
| `tbill.csv` | US Treasury bill rate used by `vix_rotation.py` and `political_favorites.py` |
| [Protocol.md](Protocol.md), `flow.csv`, `masks.csv`, `audit.py` | The first release: does the previous hour help on gold? None of 96 comparisons passed |

## Where this is going

The goal is an app that trades within limits set by its user. We are at step one.

1. Find a strategy that holds up on unseen data after costs. **We are here.**
2. Paper trade it and compare the fills with the backtest.
3. Build the app around it with loss limits, position caps and an emergency stop.
4. Consider real money only after independent review, broker permission and the user's explicit choice.

## Join in

Open an issue with an idea, or fork the repo and send a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) explains what to include.
