# Results

Updated 31 December 2026. These are historical studies and a separate, dated paper simulation. No real money was traded.

**Latest:** [Gold order flow and timing](#13-gold-order-flow-and-timing) · [Combining indicators](#9-combining-indicators) · [Futures and fees](#10-futures-and-fees) · [Replays and calendar](#11-replays-and-calendar) · [Paper trading](#12-paper-trading-snapshot)

**How to read this.** "After costs" means after the charges described for that study. Some use quotes, others use assumptions. R is the amount risked on a trade, so +0.10R means making 10% of the risk on average. A bp is 0.01%. The t-value shows how far a result sits from luck: around 2 is interesting for a single idea, and the bar rises with every extra idea tried.

At least one lead is still being checked and is not described here.

## 1. Published and viral strategies

### Noise zone day trading

Source: [Zarattini, Aziz and Barbon, "Beat the Market", 2024](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4824172). Every half hour, go long if price is above its usual range for that time of day and above VWAP. Go short if it is below both. Close by the end of the day. Position size goes up to 4x when markets are calm.

| Test at real bid and ask prices | Strategy | Just holding (price only) |
|---|---:|---:|
| S&P, May 2024 to 24 December 2026 | +7.6% | +47.5% |
| Nasdaq, same dates | +47.8% | +60.6% |
| Nasdaq, November 2010 to 2019, cost of 1 point a trade | +45.0% | +310% |
| The same, cost of half a point | +165.9% | +310% |
| Gold day session, 2016 to 2026 | -20.7% | not compared |

- The paper's data ends in April 2024, so the first two rows are months it never saw.
- Without its best five days, the Nasdaq version made 6.3% instead of 47.8%. Entering one minute late cut it to 26.8%.
- We fixed the cost at 1 point before running 2010 to 2019, so that test is a miss. The half-point row is for reference. The strategy is out of the market every night, so it takes less risk than holding.
- Our yearly S&P results correlate 0.95 with an [independent rebuild by Paz](https://doi.org/10.2139/ssrn.7290621).

### VIX Rotation 30

Source: [@WheelieInvestor](https://x.com/WheelieInvestor/status/2136974362452599052). Run `vix_rotation.py` to see it.

| $1,000 start | The rule | Holding QQQ | Worst drop |
|---|---:|---:|---|
| February 2010 to December 2026, his test | $46,050 | $15,754 | 38% vs 36% |
| March 1999 to February 2010, earlier years | $696 | $841 | 88% vs 83% |

- His arithmetic is right. Our rebuild matches to the dollar.
- TQQQ did not exist before 2010, so the earlier years use a rebuilt version. Its daily moves match the real fund with a correlation of 0.9986.
- The settings look lucky. Doing the weekly check on the second trading day instead of the first gives $25,763. The typical result of 972 nearby versions is $28,535.

### An "AI trading engine" that scans 84 markets

Source: [@cryptonobler](https://x.com/cryptonobler/status/2137088345276657738), who says anyone can turn $50 into $20,000 to $30,000 overnight. The post names six modules but gives no entry, exit or threshold, so there is no strategy to copy. In the video, the win rate, worst drop and Sharpe ratio never change while the balance grows from $1,028 to $25,896.

So we tested the idea behind it, with our own rules written down first. Every Monday, take the 84 most traded coins and rank them on four signals: price momentum, buyers' share of volume, average trade size and activity. Average the ranks and hold the best 17 for a week. This covers August 2020 to December 2026 and includes about 200 coins that later stopped trading.

| Paying 0.15% on everything traded | $1 became | Worst drop |
|---|---:|---:|
| Best 17 by all four signals | $0.23 | 99% |
| Best 17 by momentum alone | $0.21 | 99% |
| Holding all 84 | $0.26 | 98% |
| Holding each coin only while it was rising | $1.47 | 76% |
| Holding bitcoin | $4.19 | 75% |

- None passed. Ranking on all four signals added 0.08% a week over holding everything, which is noise (t 0.33).
- Holding coins only while they rose avoided much of the crash. It still trailed bitcoin, and the gain could be luck (t 0.99).
- With perfect foresight, buying the best of the 84 coins every single day without leverage typically took 35 days to turn $50 into $20,000. The fastest stretch took 14.

Run `many_coins.py` to repeat this. It was written separately from our main test and uses a different copy of the data. The two agree.

### Buying political favourites on Polymarket

Source: [@goatyishere](https://x.com/goatyishere/status/2136789958253785428), "How to Make $300 a Day on Prediction Markets". It builds on [Page and Clemen, 2013](https://doi.org/10.1111/j.1468-0297.2012.02561.x), a real study of an older betting site: long before an event, the likely side tends to be a little too cheap. So buy political outcomes priced above 50 cents with more than 100 days to go, and hold them until they settle.

We tried it on every political market with at least $1,000 traded, buying once at 50 to 95 cents, from December 2022 to August 2026. The listed price is often one nobody can buy at. So in markets under $250,000 we used what the next buyer really paid, and in bigger ones the listed price plus 1 cent.

| After the 5% fee rate | Bets | Average price | Won | Profit per bet | Treasury bills, same days |
|---|---:|---:|---:|---:|---:|
| All political favourites | 2,562 | 83.4 cents | 85.1% | +0.97% | +2.07% |
| Only NO on one name in a race of three or more | 1,055 | 83.8 cents | 85.3% | +1.12% | +1.84% |

- **The bias is real but small.** Favourites won 1.7 points more often than their price implied (t 2.20). The post's formula expected 4.6% profit on these same bets.
- **Neither version passed.** The money was tied up for about six months a bet and earned less than Treasury bills, though that gap could be luck (t -1.04 and -0.71).
- **$300 a day would take millions.** The post's own example puts in $802 for an expected $51.51 after 683 days. That is 8 cents a day, so $300 a day needs about $3.2 million. At the profit we measured it needs $5.9 million.
- **The formula contradicts itself in big races.** On 27 December, NO on all 39 Republican names on offer cost about 10 cents more than it pays if one of them wins. The formula says the same bundle is worth about 31 cents more than it costs.
- Since 9 December the international site pays 5% a year on some positions. If every bet had earned that, the result would have been 1.5% ahead of Treasury bills, which could still be luck (t 1.59).

Run `political_favorites.py` to repeat this. It was written separately from our main test, and the two agree.

### "Buy the lower low" on the S&P 500

Source: [@domisliifee](https://www.tiktok.com/@domisliifee/video/7723681082721258765), a ten-minute supply and demand lesson. When the 4-hour chart is rising, wait for a lower low on the 5-minute chart and mark that candle as a zone. Buy when price comes back to the zone and then breaks the previous candle's high. The stop goes just under the zone and the target is 1.5 times the risk. The video says "mathematically you have to be profitable" because the wins are bigger than the losses.

We read the exact rule from the trades on his screen. Our program finds all five trades he takes in the video. Four end the same way. The fifth misses its target by 0.4 points on our prices and becomes a loss.

| S&P 500 prices | Trades | Won | Average result | Random buys in the same uptrend |
|---|---:|---:|---:|---:|
| First feed, October 2019 to December 2026, real spread | 3,101 | 37.9% | -0.053R (t -2.39) | -0.073R |
| Second feed, January 2020 to November 2026, 0.5 point spread | 2,987 | 39.0% | -0.027R (t -1.16) | -0.030R |
| Second feed, November 2010 to December 2019, 0.5 point spread | 3,573 | 36.0% | -0.103R (t -4.96) | -0.127R |

- **Bigger wins are not enough.** With a target of 1.5 times the risk, 40% of trades must win just to break even. It never got there over any of these periods.
- **The zone added almost nothing.** Buying at random moments in the same month, hour and uptrend, with the same stop size, did about as well.
- **There is a small edge before costs,** between +0.04R and +0.09R a trade. The spread is bigger than that.
- **The "LL" label is late.** The indicator prints it four candles after the low, so an old chart makes it look like the low was marked as it happened. Waiting for the label did no better: 3,193 trades, -0.067R (t -3.22).
- On the first feed, the mirrored sells also lost (-0.13R), and so did buying and selling the Nasdaq the same way (-0.05R and -0.09R).

Run `lower_low.py` to repeat the second and third rows. It was written separately from our main test. Given the same prices, the two agree on all 3,100 finished trades.

### A fair value gap entry from TikTok, with bigger bets on better setups

Source: [@bigescoe](https://www.tiktok.com/@bigescoe/video/7724229970725178637), who shows $7,565.50 of closed profit. We could not verify that figure. Price returns to a 1-hour fair value gap, sweeps a low on the 1-minute chart, breaks back up through a small opposing gap and retests it. Buy there, with the stop under the sweep and the next 1-hour gap as the target. Sells are the mirror image.

The video leaves some details open, so this is our reading of it, not his exact method. He also adds to trades, and we did not.

| 2020 to November 2026, after costs | Trades | Average result |
|---|---:|---:|
| Gold | 424 | -0.235R |
| GBPUSD | 397 | -0.554R |
| EURUSD | 406 | -0.582R |
| USDJPY | 334 | -0.609R |

- **It loses on all four markets.** Taking away every cost except the spread still left it at about -0.31R a trade.
- **Betting more on better setups did not rescue it.** We scored each setup out of 100 and risked $0 to $1,500 on it. Handing out the same bet sizes at random did as well or better in 94.5% of 1,000 tries.
- We also asked how often it would make $3,000 in one week on a simulated $100,000 account. The best of six ways to size the bets managed it in 20 of 179 weeks.
- Our data has gaps. Those 179 weeks are only half of the calendar: none are from 2021 or 2022, and three are from 2023.

### Effects from academic papers

Judged only on dates after each paper's own data.

| Idea | After costs, per trade | Verdict |
|---|---:|---|
| Sell EURUSD / GBPUSD into the ECB fix (Krohn et al., 2024) | -0.34 / -0.86 bp | Failed |
| Buy EURUSD / GBPUSD after the London fix (same paper) | -0.40 / -0.42 bp | Failed |
| Month-end hedging into the London fix (Melvin and Prins, 2014) | +5.46 bp | Passed, then lost on two further checks. Rejected |
| Nasdaq futures from 2 to 3 AM New York | -0.54 bp | Failed |
| Nasdaq last half-hour momentum | -0.72 bp | Failed |
| SPY around month-end and Fed days, 2020 to 2026 | | No edge over holding |

## 2. Chart patterns

How often each pattern won in its textbook direction on 15-minute charts, before costs. The stop and target are the same size, so 50% is break-even.

| Pattern | Nasdaq, gold, bitcoin | Three currency pairs |
|---|---:|---:|
| Fair value gap retest | 50.8% | 50.5% |
| Order block retest | 49.5% | 49.9% |
| Liquidity sweep and reclaim | 49.3% | 49.6% |
| Double top or bottom | 46.8% | 47.7% |
| Head and shoulders | 49.3% | 50.8% |
| Flag breakout | 48.1% | 47.9% |
| Previous day's high or low breakout | 53.0% | 50.0% |
| Opening range breakout | 51.7% | 50.1% |
| RSI 30/70 reversal | 49.1% | 49.9% |

After costs, every one of these lost money.

**A popular combination:** price sweeps a high or low, then forms an inverse fair value gap. Enter there, with a target equal to the risk.

| Market | Trades | Won | Needed to cover costs |
|---|---:|---:|---:|
| Nasdaq futures, 1-minute, 2020 to 2025 | 1,227 | 50.0% | 51.9% |
| Gold, 15-minute, 2016 to 2026 | 1,043 | 56.4% | about 56% |
| Three currency pairs, 15-minute | 3,168 | 52.1% | about 57% |
| 18 futures, hourly, two years | 755 | 53.2% | about 53% |

With a trailing stop instead of a fixed target, the 15-minute gold version made +0.104R after costs from 2016 to 2026 (t 1.68). It then lost 0.078R a trade on 2009 to 2015, years it had never seen. It needs a very tight spread to work at all.

## 3. Gold

- **Outside drivers:** nine daily rules using real interest rates, the dollar, fund holdings, futures positioning and Shanghai prices. None passed.
- **News:** four rules around inflation, jobs and Fed announcements. None passed.
- **Patterns with trailing exits:** 152 tests. None passed.
- **Direction models:** 12 tests of self-adjusting models at 15 minutes, 1 hour and 4 hours. None passed.
- **Size of the move:** this does work. A model that keeps adjusting explained 67% of the variation in the next hour's move and 73% over four hours. A standard ATR explained 45% and 41%.

Trading gold for a few minutes is expensive:

| Holding time | Cost as a share of a typical move |
|---|---:|
| 5 minutes | 23% |
| 15 minutes | 14% |
| 1 hour | 7% |
| 4 hours to 1 day | about 4.5% |
| 1 month | 19%, mostly overnight financing |

### Does the day of the week matter?

2,635 trading days from January 2016 to 24 December 2026, from 6:05 PM to 4:55 PM New York time.

| Day | Days gold rose | Average move |
|---|---:|---:|
| Monday | 50.9% | -0.02% |
| Tuesday | 52.2% | 0.00% |
| Wednesday | 53.6% | +0.06% |
| Thursday | 49.7% | +0.02% |
| Friday | 56.3% | +0.06% |

- **No day stands apart from the others.** The widest gap is Monday's, at t -1.02. Fridays lost money on average in 2021 and 2026.
- We then tried 550 "if this, then that" rules, half buying and half selling. They combined the weekday, the time of day and one condition, such as yesterday's direction, the trend or RSI. The best score on 2016 to 2021 was below what shuffled data usually gives.
- **Rules that did well early did no better later.** The link between early and late scores was -0.04.
- Trading the best past rule each year, from 2019 on, lost 1.4% in total before leverage.

### Can a forecast of the size of the move improve a setup?

We can forecast how far gold will move, so we used that to decide when to sit out and how much to risk. The trades come from the 15-minute gold setup with a trailing stop in section 2, buying and selling. The forecast explained 68% of the variation in the next four hours' move on years it had not seen.

| After costs, per unit risked | 2017 to 2026 | Random version did as well or better | 2010 to 2015 |
|---|---:|---:|---:|
| Take every trade | +0.107R | | -0.121R |
| Skip when a small move is expected | +0.099R | 59% | -0.282R |
| Skip when costs are high for the expected move | +0.087R | 89% | -0.117R |
| Bet more when a big move is expected | +0.114R | 44% | -0.183R |
| Bet less when a big move is expected | +0.101R | 57% | -0.063R |

- **None of the four passed.** Knowing how far gold will move did not tell us which trades would work.
- Betting less before big moves cut the loss in 2010 to 2015, but the setup still lost money.
- From 2017 to 2026 buys made +0.201R and sells +0.020R. Both lost in 2010 to 2015, so we do not treat "only buy" as a rule.
- We have studied these years before, so this can reject an idea but not prove one.

## 4. Bitcoin up/down markets

Polymarket's 5-minute and 15-minute markets.

- We tried 1.57 billion indicator rules on each. None beat the real market price.
- The 100 best rules from 2017 to 2021 do still predict direction slightly, but the price already includes it. On late 2026 markets they made 0.06 cents a share before costs and lost 2.14 cents after.
- Fourteen simple rules on 4,320 back-to-back 15-minute markets, such as buying the favourite or following the last window: none passed.
- In August 2026, settlement changed from a single price to a 60-second average. Backtests built on the old rule no longer match real results.

### The "95 cent sniper"

Source: [a video by Moon Dev](https://x.com/moondevonyt/status/2136794172971790646), who shows the full code. In the last minute, once a side is worth 95 cents or more, the bot waits with a buy order at 95 cents. A win pays 5 cents and a loss costs 95, so it needs to win about 95% of the time.

We replayed it on real trades in all 8,640 five-minute markets from 26 November to 25 December 2026. "Generous" assumes our order was first in line. "Strict" assumes it was last.

| Version | Orders filled | Won | Needed | Per share |
|---|---:|---:|---:|---:|
| Latest version (bitcoin's lead is small), generous | 2,414 | 94.4% | 94.1% | +0.31 cents (t 0.67) |
| Latest version, strict | 1,931 | 93.0% | 94.1% | -1.15 cents (t -1.98) |
| Earlier version (big lead), generous | 113 | 92.0% | 94.4% | -2.36 cents (t -0.94) |
| Earlier version, strict | 86 | 89.5% | 94.3% | -4.74 cents (t -1.45) |

The catch is who fills the order. A side worth 95 cents went on to win 97.7% of the time. But a side on its way to losing has to fall back through 95 cents, so the order was filled on all 136 losers. Winners often never come back, so it was filled on only 40% of them.

Run `five_minute_bot.py` to repeat this. It was written separately from our main test, and the two agree.

### Five-minute against fifteen-minute "arbitrage"

The same video suggests buying Up in one market and Down in the other when both end at the same moment. Both settle on the same price but start from different ones, so the order matters:

- Up on the **lower** starting price plus Down on the **higher** one always pays at least $1.
- The other way round pays nothing if the price ends between them. That happened in 36% of 1,344 pairs.

The safe pair cost $1.40 on average and paid $1.36. In 11% of pairs it dipped under $1 for a moment, usually with about 9 cents of profit available in total. One second later the average gain was 0.1 cents, which is nothing (t 0.05).

### A bot that "never sells"

[This post](https://x.com/smaaaaliy/status/2136923986487554451) says a bot made $47,600 from 19 to 25 December. We checked the wallet's public trades.

- **True:** we count 40,173 buys, no sells, $1.03 million bought, 60% of markets profitable and $51,000 made after fees.
- **Left out:** it lost about $5,000 over the six weeks before, and about $9,800 in the day after.
- Two long shots bought under 10 cents made $26,600 of that week. Without them it made $24,400.
- It is hard to copy. Two seconds after it buys, the same side costs 2.0 cents more. Its whole profit is 2.3 cents a share.

### Copying the top crypto traders

We took the ten most profitable crypto accounts on Polymarket's monthly leaderboard and split their last 90 days into three months. An account had to make money in all three, and still be ahead in the latest month without its best day.

- **Two of ten passed.** A monthly leaderboard picks people who just had a good month, so even that flatters them.
- **The first had stopped trading.** Its last trade was on 8 November. The later profit came from positions it already held, so there was nothing to copy.
- **The second trades too finely to copy.** We matched its buys and sells across about 40,000 trades and found $60,570 of profit before costs. Getting a price 1 cent worse on each side turns that into a loss of $177,158.

This says nothing about whether those accounts are skilled. It says that following them from public data would not have paid.

## 5. Very large searches

- 644 million settings on gold and three currency pairs. The few that looked good on 2016 to 2020 lost money or went flat afterwards.
- 7.7 billion three-condition rules on gold and Nasdaq. Nothing passed, but the way we scored them had a fault. See below.

**Correction, 27 December 2026.** Those searches counted overlapping signals as separate trades, which favoured rules with a few long clusters. To measure the damage, we hid fake edges of known strength in the hourly gold data and checked whether each search could find them.

| Strength of the hidden edge (annual Sharpe ratio) | Old search found | Corrected search found |
|---|---:|---:|
| 1.2, a good but modest strategy | 0 of 20 | 0 of 20 |
| 2.4 | 0 of 20 | 10 of 20 |
| 3.6 | 0 of 20 | 17 of 20 |
| 4.9 | 2 of 20 | 20 of 20 |

The corrected search only counts trades that do not overlap. We checked it against a separate recount of 300 rules with no differences.

**What the rerun shows**

| Search | Rules | Best score, real data | Best score, scrambled data | Passed |
|---|---:|---:|---:|---:|
| Hourly gold with news, rates, dollar and fund data, long | 1.39 billion | 3.74 | 3.69 to 3.92 | 0 |
| The same, short | 1.39 billion | 4.20 | 3.73 to 3.97 | 0 |
| Hourly gold, indicators and chart patterns, long and short | 2.47 billion | 5.25 | 4.59 to 5.30 | 0 |
| 15-minute gold, same rules | 2.48 billion | 5.46 | 3.73 to 4.81 | **1** |
| Hourly Nasdaq futures, same rules | 2.45 billion | 6.27 | 5.10 to 5.69 | 0 |
| 15-minute Nasdaq futures, same rules | 2.46 billion | 7.14 | 5.16 to 6.33 | 0 |

To pass, a rule had to work again in two later periods it was not chosen on. The scrambled data shows how good the best rule looks when there is nothing to find.

**One gold rule passed.** We then tried it on two periods the search had never used, 2009 to 2015 and 2021 to 2022. It picked good moments in both (t 5.69 before costs). After the spread, a fee and overnight interest it made nothing in the first period and +0.04R a trade in the second (t 0.37). That is a lead, not a strategy. Whether it pays depends on the real spread at the time of day it trades, which we are checking next.

**The best Nasdaq rules looked promising as a group,** so the top 100 got one final test on 2026, which the search had never seen. They made +0.004R a trade (t 0.07), which is nothing. Closed.

So a very strong hidden edge in hourly gold is unlikely, but a modest one could still slip through. Testing billions of ideas sets the bar that high. The same modest edge tested as one of just 20 ideas was confirmed 79% to 88% of the time.

`luck_test.py` shows the same problem on random prices. The best of 2,000 rules turns $10,000 into about $27,000 with nothing there to find. With a small real edge hidden in the prices, searching 2,000 ideas confirmed it 3% of the time and searching 20 confirmed it 28%. The experiment comes from [@imryven](https://x.com/imryven/status/2136170259040133551).

## 6. A cheap "instant funded" account

We read one firm's terms for its $39 account with a simulated $10,000 balance. Your best day can be at most 15% of your total profit, so you need at least seven winning days before any payout.

We then simulated a trader with no edge who stops each day at +$55. They were paid at least once in 25% to 39% of simulated years and collected $74 to $166 on average, but most collected nothing. That assumes the firm always pays. Run `instant_account.py`, and change the rules at the top to match any firm.

## 7. First release: does the previous hour help on gold?

None of 96 comparisons passed. The method is in [Protocol.md](Protocol.md) and the data in `flow.csv` and `masks.csv`. `audit.py` checks the counts.

## 8. A list of 115 ideas, and what followed

We wrote down 115 questions about entries, exits, filters, position sizes and prop account rules, then worked through them.

| Outcome | Ideas |
|---|---:|
| Failed | 55 |
| Not enough evidence either way | 22 |
| Descriptive checks, with no pass or fail | 19 |
| Could not be tested without data we do not have | 16 |
| Partly tested | 1 |
| Nothing in the recording to test | 1 |
| Kept for a retest on new dates | 1 |

None is ready to trade. These ideas share the same price history, so they are not 115 independent tests.

### Short-term ideas

Each trade risks a planned $500. Results use the higher of our two cost settings. Where two amounts are shown, they are the best and worst case across price feeds and periods.

| Idea | Trades | Result |
|---|---:|---:|
| Six EURUSD and GBPUSD rules: one pair leading the other, and reversals at the London fix | 9,313 | -$4,741 to -$90,292 |
| GBPUSD: fade a false break of the Asian session range | 728 | -$2,002 to -$20,236 |
| Sell USDJPY just before Wednesday's triple overnight charge | 902 | -$5,846 to -$37,203 |
| Follow the dollar when EURUSD, USDJPY and gold all agree at 8:30 AM New York | 485 | -$64 to -$19,516 |
| Nasdaq futures: follow five minutes of 90% one-sided volume | 2,041 | -$44,870 and -$47,640 |

Trade counts add up both price feeds, so some are the same trade seen twice.

**Fading a sudden gold candle.** Bet against any 1-minute candle three times its normal size. We tried two stop sizes and two reaction times on 1,053 signals from 2024 and 2025. Every version lost, by $0.14 to $0.31 an ounce after the spread and a $0.16 fee.

### Can a small local AI model pick trades?

We tried [lev-350m](https://huggingface.co/franckverrot/lev-350m), a free 361-million-parameter model that answers multiple-choice questions and runs on an ordinary PC.

| Gold breakouts, 2016 to 2017 and 2021 to 2025 | Trades | Average result |
|---|---:|---:|
| Take every setup | 1,630 | -0.091R |
| The model's picks | 1,316 | -0.086R |

- Random picks of the same number did as well or better 34% of the time.
- We also asked it whether 1,367 central bank sentences were hawkish, dovish or neutral. It got 52% right. A plain word list got 55%, and always giving the most common answer got 45%.

This covers one small model and two jobs. It is not a verdict on AI in trading.

## 9. Combining indicators

**Requiring two signals to agree mostly saved trading costs.** It did not give us a profitable rule we could rely on. We combined decisions on the same day and at the same time. We did not add the profits of strategies that would have taken the same trade.

We started with 64 rules, corrected two calculation errors and added another 64. The [guide](indicator_guide.csv) labels the original rules O01–O64, the additions N01–N64 and 16 filters F01–F16. Filters decide whether to trade, not which side to take. The additions include volume surprises at the same time of day, the shape of recent price moves, differences between two markets, and how far prices moved for the volume traded. These are not 128 independent sources. On readings where both pointed in a direction, 40 additions agreed or disagreed with an original at least 90% of the time. Some hardly ever gave a signal together.

### How many settings survived?

Each row below keeps only settings that cleared the preceding rows. A setting is a choice of rules, market, timing and execution, not a trade. The expansion tested selected combinations, not every possible subset.

| Check | Original 64, corrected | Expansion candidates | Expansion controls |
|---|---:|---:|---:|
| Registered | 32,811,216 | 53,380 | 1,440 |
| Enough signals | 22,483,590 | 44,392 | 1,170 |
| Complete prices as well | 20,198,394 | 41,188 | 932 |
| Profitable after ordinary costs | 192,831 | 923 | 6 |
| Profitable in all four cases | 1,508 | 20 | 0 |
| Profit factor at least 1.10 at double cost | 253 | 6 | 0 |
| Profitable in at least three year periods | 112 | 5 | 0 |
| Not dependent on a few big wins | 19 | 1 | 0 |
| Passed the check for searching many rules | 0 | 0 | 0 |

The [stage counts by family](fusion_stages.csv) include all 54,820 expansion settings. Of those with enough signals, 3,204 candidates and 238 controls lacked complete execution prices. These are unresolved, not losses or zeroes. In the [single-rule results](single_rules.csv), no original or new single passed all four cost and timing cases. Blank medians mean there was no fully priced setting with enough activity. The medians are net dollars per setting over the window, not dollars per trade. Each of the 14 fully priced all-128 votes and 1,792 fully priced leave-one-out votes lost at ordinary costs. The 20 candidates that stayed profitable across all four cases were all on Nasdaq and fell into 13 overlapping groups. The only setting left before the final check used the **off** side of a filter, not the on side.

**What we simulated.** We reused 718 sessions from June 2016 through December 2019 on S&P 500 (ES) and Nasdaq-100 (NQ) futures. We used full-size continuous charts with the dollar value of one micro contract, even before micros existed. The round trip cost $4 for MES or $2.50 for MNQ: $1.50 in commission and one tick of friction each way. We doubled the entire cost, delayed entry by a minute and applied both changes together. Contract rolls, timestamp labels and actual micro fills were not independently verified.

We used completed bars before 11:15, noon, 1:00 or 2:30 p.m. New York time. The original study compared a time exit, a stop with a target and a trailing stop. The expansion used a fixed exit 30 minutes after the decision, even for delayed entries. It also checked the first change into a nonzero direction every five minutes from 11:15 to 2:30, using 11:10 as the starting reading. Two adjacent readings had to exist. A veto meant no retry that day. Each setting could enter at most once a day. Filters compared the current reading with the median of the prior 20 valid observations at that clock.

**What counted.** At least 150 signals and at least 30 in each full year, 2017–19. Profit factor is total gains divided by the size of total losses. We removed the best 5% of trades and, separately, the best month. The rule had to remain profitable both ways, with no quarter contributing more than 35% of total net profit. The last check raised the evidence requirement to allow for 35 million attempts, using blocks of 5, 10 and 20 sessions. It assumes independent, symmetric block signs and can miss real but modest effects. It is not proof that every possible rule fails. Neither round used 2020 or later to score these combinations.

**Why fewer trades looked better.** On 711 days with complete prices for both markets, we compared following each signal with simpler choices. Under doubled costs and a one-minute delay, requiring an original and a new signal to agree improved the average result by $1,916.21 over the average of the two singles. Avoided costs accounted for $1,905.04 (99.4%). Before costs, the improvement was just $11.17. The agreement rule still lost $1,529.04 on average over the period. Requiring two new signals to agree actually reduced gross profit by $1.18.

Trading on the first change lost $237.08 more on average than taking the same number of trades at the same times with simple directions. None of the six [paired comparisons](paired_checks.csv) passed. A is the first choice named, B the benchmark. Each number is an average across alternatives, not a portfolio. We moved the trade dates around within each year 999 times. The difference had to beat at least 992 shifts. The rule also had to make money, beat its benchmark in all four cases and clear a separate evidence check. We only used the common days for this comparison, not to remove missing fills from the original tests.

The [methods table](research_methods.csv) distinguishes 12 methods run, two partly covered and ten not run in this expansion. [Another 18 designs](data_needs.csv) require better data. For example, candle volume cannot tell us the order in which buyers and sellers traded at each price.

## 10. Futures and fees

An earlier [four-market search](futures_screen.csv) covered 25 trading ideas with different entries and exits. We tested ES and NQ from June 2016 through 2021. Gold (GC) and silver (SI) had only October 2025 through September 2026 in this screen, too little history to qualify. Each rule could trade once per day. We charged $1.50 per round trip plus a tick each way, used micro-sized values, filled stops first in ambiguous bars and checked delayed entry and doubled costs.

| Historical search | Settings | With sufficient observations | Advanced |
|---|---:|---:|---:|
| Futures ideas | 1,008,000 | 123,243 | 0 |
| Sham filters used for comparison | 144,000 | 17,278 | 0 |
| Eight-input combinations on ES and NQ | 3,792 | 2,142 | 0 |

The first two rows required at least 200 priced trades with no unresolved executions. Of the 1,008,000, 4,853 made money at ordinary costs, 716 at doubled costs and 29 Nasdaq settings also met the stability checks. None cleared the search adjustment. We did not move on to later index dates.

The [eight-input study](eight_inputs.csv) reused those index dates. It tested price versus the volume-weighted average, moving averages, the opening range, volume, momentum, range position, failed breakouts and gaps. Rules required agreement or allowed one abstention, with no opposing votes. Entries were at fixed times, exiting at 3:55 p.m. Eastern. We required 100 priced trades and at least 15 in each of four full years. Of 265 settings positive at ordinary cost, double cost, delayed entry and without their five best trades, just 19 had no unresolved fills. None survived all checks.

**Passing an evaluation is different from getting paid.** In a separate $50,000 simulation we compared fixed rules, sizes and reset limits over rolling 182-day windows. The model required a $3,000 evaluation gain, a trailing end-of-day loss limit of $2,000 and a buffer before the first withdrawal. We credited no payout on unresolved paths. In all 504 [fee scenarios](fee_scenarios.csv), the mean cash result per start was negative after simulated charges. The maxima in separate columns can come from different variants. Starts overlap: for gold there was just one separated window, so it cannot tell us how stable the result is. These are historical assumptions, not current offers, purchases or payouts.

A different exercise used 29 non-overlapping 84-day windows and a fixed ten-micro Nasdaq proxy at $32.20 per round trip. One account passed once. Five exact copies passed five times, all in the same window. Rotating the signals across five accounts produced no passes. None reached a first eligible request. Average simulated results per window were −$54.14, −$270.69 and −$245.00 respectively. Duplicating the same trades also duplicated the fees.

## 11. Replays and calendar

### Would the chart rules have paid?

We translated public descriptions into simple mechanical rules, not copies of the authors’ software or records. A catalogue of 58 listings is not 58 tested strategies. We reconstructed ten in the first pass, then tried two Bitcoin rules separately. A lead still being checked is not identified here.

| What we checked | Result and limitation |
|---|---|
| Hourly Bitcoin trend, 2020–23 | 629 trades at $1,000 notional each. $1,014.27 gross less $1,510.64 in fees and slippage gave **−$496.37**. We charged 12 bp each way. Double costs gave −$2,007.01. A separate five-minute version had no valid trades and is untested. |
| Three index entry patterns, October 2019 to December 2026 | All three lost after assuming one Nasdaq point or half an S&P point per round trip on proxy prices. The most frequent Nasdaq rule had 6,615 trades, averaging +0.010R before costs and −0.062R after. |
| First 15-minute range break | Nasdaq lost 0.21 bp per trade exiting at 11 a.m. and made 2.67 bp exiting at 3:55 p.m. The later result was weak. The small-cap fund sample had just 52 trades. No option prices were tested. |
| Five setups in three markets, 2023–24 | All 12 combinations with at least 100 active days lost after costs. Three were too rare. The only positive row had eight trades. Across rows, 48 paths remained unresolved. |
| Seven directions at 10 a.m., 2023–24 | Six had enough observations. All seven lost on priced calls. The S&P gap rule got 164 of 292 directions right but still lost about 0.14 bp per trade. |
| News window | From 30 minutes before to 15 minutes after major US releases, stops came faster. We did not establish that skipping the window improved returns. Normal costs can understate spreads around news. |
| Six rules across 58 markets | Of 1,020 tests, 77 had too few trades, 50 looked interesting before allowing for luck and 893 did not. None cleared that hurdle. The screen used a cost snapshot and omitted funding. |
| Four rules on the venue’s own short histories | 448 tests and eight pooled checks. None passed. Available history was capped at 500 candles per interval. No independent implementation check for this scan. |

The [replay table](replay_results.csv) reports total dollars for five-minute setups and mean basis points per priced call for the 10 a.m. readings. Dollar runs risked a planned $100 per trade on midpoint prices and charged 0.94 bp for Nasdaq, 1.50 for the S&P and 1.61 for gold round trip. The index assumptions may be optimistic. The 10 a.m. test used 10:05–11:05 Eastern bid and ask prices plus 0.25 bp per side, with no extra commission. One missing quote pair was unresolved, not a flat return.

**Short history and gaps.** After correcting a timing error, three mechanical [trigger checks](trigger_review.csv) on roughly 13.5 hours of reused history had 187 priced exits and one unresolved fill. The 37 exits after gaps mattered. Across these overlapping simulations, net was −$1,466.53, or −$2,921.03 when charging the worse of the stop and the next active exit after gaps. That is a sensitivity check, not a worst case or a portfolio. No complete funding or depth model was available. A separate 24-hour paper observation stopped scoring after a feed interruption with a position open. It had no scored exits and no verdict.

### Calendar patterns are descriptive

[Calendar summaries](calendar_summary.csv) cover 827 groups, using daily price returns for 2001–25, or 2015–25 for Bitcoin. Returns are percentages before costs, dividends and taxes. We omit percentages for groups with fewer than ten observations. A blank is not zero. The week-of-month label uses Friday’s date. SPY averaged −0.045% in the third week, while the S&P index averaged +0.096%. Quarterly ex-dividend dates can pull the fund price down. The two series are not independent evidence for a trade.

Bitcoin uses UTC weekends. Gold futures can jump on rolls. We excluded long interruptions and daily USD/JPY returns touching three suspect dates. Opening and overnight splits are for the two index funds only. An ISO week can straddle New Year. Hundreds of groups on already studied dates are useful for asking questions, not for choosing a trade after seeing the answers.

## 12. Paper trading snapshot

**29 December 2026, 10:26 p.m. Eastern.** These are separate simulations with $25,000 each, not a combined account. At this snapshot 60 decisions led to 12 simulated fills. Nine had closed, one with a gain and eight with losses. Eight expired on time and one hit a stop. Three remained open. The numbers below include costs on closed trades only.

| Book | Closed | Open | Closed net |
|---|---:|---:|---:|
| A | 1 | 1 | −$19.30 |
| B | 2 | 0 | −$5.51 |
| C | 2 | 0 | −$61.31 |
| D | 1 | 1 | −$1.18 |
| E | 1 | 1 | −$21.74 |
| F | 2 | 0 | −$26.42 |

The [snapshot](paper_snapshot.json) separately counts 1,000 configurations with 237 closed and 23 open simulated trades. Another 4,872 comparisons are not additional independent bets. Several rules can react to the same move. There are too few exits in the six books to rank them, and this is not a live tracker.

Run `python check_update.py` in the repository to check the counts, cost arithmetic and snapshot against the published files. It does not download data, replay the original feeds or test a new strategy.

## 13. Gold order flow and timing

**Heavy buying or selling alone did not tell us which way gold would go next.** This is a small historical sample, not a live trading record.

| Question | What happened |
|---|---|
| Did unusually large trades or faster trading signal direction? | The relationship changed sign across dates at every horizon we checked: 1, 5 and 15 minutes. |
| Did recent momentum help predict the next one-minute candle’s opening price? | With 15 seconds left, the forecast missed by 8.93 ticks on average versus 8.69 for simply using the last trade. The last trade was closer on average on every date. |
| Could a model copy trades chosen with hindsight? | On 48 later Micro Gold sessions it lost $85 per session per contract at $3.50 round-trip cost and $119 at $5.50. Staying out made $0. |
| Could different exits rescue the entries? | On identical entries, no alternative reliably beat a target of twice the initial risk after accounting for multiple comparisons. That does not prove the exits are equivalent. |

The first two checks used Gold and Micro Gold trade records from just 11 dates in three periods. Only one date had both markets. We compared unusually large buyer- and seller-initiated trades and measured trading speed against the preceding 30 minutes. We corrected a speed cutoff that originally used the whole day. These checks used trade prices, not guaranteed fills. They do not settle whether orders refilling at a price can help identify reversals.

The last two checks used five-minute Micro Gold bars from October through December 2026 after development on full-size Gold. The model could use only information available before the simulated entry. The hindsight benchmark could see future prices. The later sessions have now been used and cannot serve as a new blind test.

## Mistakes we found in our own work

1. **Overlapping trades.** See the correction in section 5.
2. **A clock error.** One free gold data source follows New York local time, not a fixed offset. In 61 of 101 months we checked, our times were an hour late. After the fix, a search that had 61 passes had 9, and all 9 lost money on later data.
3. **A pass mark that was too strict.** We demanded a profit every single year, and again without the three best trades. In simulations that rejected a genuinely good strategy (Sharpe ratio of 1) about 80% of the time.
4. **A pass mark that was too loose.** For the final Nasdaq test we only asked for a profit "above zero" after costs. The rules cleared that by 0.004R, which means nothing, so we count it as a failure.
5. **Dropping unfinished trades.** Our large searches skipped trades that hit neither the stop nor the target in time. Nobody can know that when entering. It was 28% of the trades of the gold rule that passed. The final tests include them.
6. **Prices nobody could buy at.** Our first run of the political favourites test paid the listed price plus 1 cent and showed +3.0% a bet. In smaller markets, real buyers paid 2.3 cents more than the listed price on average, and in 29% of all cases nobody bought in our price range within two weeks. Using real purchases cut the profit to +1.0%.
7. **A tie was not a crossover.** Rounding created 17 false Stochastic crosses and hid 25 others. Two CCI readings exactly at +100 were treated as above it. Those 44 readings on 43 dates changed the decision paths of 1,318,392 settings, not that many trades. With exact comparisons a second calculation matched all 367,616 original readings. The same 19 reached the final check. Their 3,676 recorded entries represented only 657 distinct date, time, market and direction combinations. See the [before and after counts](indicator_correction.csv). Only the corrected results are current.
8. **Misaligned dates in a comparison.** The shift calculation stopped on an array shape error. We fixed the date indexing and checked all nine comparisons by explicit date mapping. Separate calculations also matched 3,768,064 new direction readings and 942,016 filter states. This checks our arithmetic on the same source, not agreement with another feed.
9. **Reusing the latest close.** In the first short-history trigger trial, we used the same close both to build a price zone and to test a touch. That invalidated some touches before detection. The first version gets no performance credit. Section 11 uses separate context and evaluation times.

## Data

Prices came from Exness, Dukascopy, HistData, Binance, Yahoo Finance and Cboe, plus public Polymarket data. Raw prices are not included because we do not have the right to share them. The futures screens used [continuous minute bars from Syncster](https://huggingface.co/datasets/syncster-data/historical-market-data/tree/eff0dac55d843b3b83caec819efa213021a3e3e5/data/futures). Only derived summaries are included. The supplied tick files had overlapping rows and disagreed with minute aggregates, so we did not treat them as executable quotes.
