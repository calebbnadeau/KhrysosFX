# KhrysosFX

Open research on gold, currencies, stock-index futures, crypto and prediction markets. We take strategies that people post, sell or publish, test them on past prices with observed or estimated costs, and share what happened, including the failures.

**Research only.** Nothing here is a signal or advice. Nothing here trades real money, and no strategy in this repo has been proven profitable.

## What we found so far

Updated 31 December 2026. See the [full results](RESULTS.md), [indicator guide](indicator_guide.csv) and [paper snapshot](RESULTS.md#12-paper-trading-snapshot).

| We tested | What happened |
|---|---|
| [Gold order flow and timing](RESULTS.md#13-gold-order-flow-and-timing) | Large trades and faster trading gave no consistent direction. The model trained to copy hindsight trades lost money. |
| Combining 128 direction rules and 16 filters | Of 53,380 candidate settings, 41,188 had enough signals and complete prices. 20 stayed profitable under higher costs and slower fills. None passed the final check for luck |
| Did two signals agreeing help? | In the old-plus-new comparison, 99.4% of the improvement came from paying costs less often. The average rule still lost money |
| The original 64 rules, corrected | We fixed 44 wrong readings and reran 32,811,216 settings. The same 19 reached the last check. None passed |
| Four futures markets, eight-input combinations and simulated evaluation fees | No rule advanced. All 504 fee scenarios lost money on average per start |
| Replay rules, Bitcoin and a 58-market scan | A Bitcoin rule made $1,014.27 before costs and lost $496.37 after them. Two broader scans found no reliable result |
| Calendar patterns | [827 summaries](calendar_summary.csv). Even two ways to measure the S&P gave opposite signs for the third week of the month |
| Six separate paper books, 29 December | Nine exits: one gain and eight losses. Three positions still open. Far too early to rank anything |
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
python check_update.py         # checks the December 29 tables, no downloads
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
2. Use observed quotes when available. Otherwise state the cost assumptions and stress them.
3. Label reused dates as exploration. Reserve new dates for confirmation.
4. Raise the bar for every extra idea tried.
5. Publish the failures.

## Files

| File | What it is |
|---|---|
| [Indicator guide](indicator_guide.csv), [single rules](single_rules.csv), [stages](fusion_stages.csv), [correction](indicator_correction.csv) | What the rules measure and where they failed |
| [Paired checks](paired_checks.csv), [methods](research_methods.csv), [data needs](data_needs.csv) | What agreement added, 24 ways to test an idea and 18 questions we could not price |
| [Futures](futures_screen.csv), [eight inputs](eight_inputs.csv), [evaluation fees](fee_scenarios.csv) | Search counts and hypothetical account economics |
| [Replays](replay_results.csv), [triggers](trigger_review.csv), [calendar](calendar_summary.csv) | Historical summaries, not executable prices |
| [Paper snapshot](paper_snapshot.json), [summary checker](check_update.py) | Dated simulation counts and an offline check of the published tables |
| [RESULTS.md](RESULTS.md) | Published findings, assumptions and our own mistakes |
| `luck_test.py`, `vix_rotation.py`, `instant_account.py`, `five_minute_bot.py`, `many_coins.py`, `political_favorites.py`, `lower_low.py` | Experiments you can run |
| `tbill.csv` | US Treasury bill rate used by `vix_rotation.py` and `political_favorites.py` |
| [Protocol.md](Protocol.md), `flow.csv`, `masks.csv`, `audit.py` | The first release: does the previous hour help on gold? None of 96 comparisons passed |

## Where this is going

The goal is an app that trades within limits set by its user. Paper experiments test the mechanics while we look for evidence.

1. Find a strategy that holds up on unseen data after costs. **We are here.**
2. Compare a qualifying rule’s paper fills with its backtest.
3. Verify loss limits, position caps and an emergency stop before considering any real use.
4. Consider real money only after independent review, broker permission and the user's explicit choice.

## Join in

Open an issue with an idea, or fork the repo and send a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) explains what to include.
