# Results

Updated 27 December 2026. Every test here uses past prices. No real money has been traded.

**How to read this.** "After costs" means the spread and a fee are charged on every trade. R is the amount risked on a trade, so +0.10R means making 10% of the risk on average. A bp is 0.01%. The t-value shows how far a result sits from luck: around 2 is interesting for a single idea, and the bar rises with every extra idea tried.

One lead is still being checked and is not described here.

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

## 4. Bitcoin up/down markets

Polymarket's 5-minute and 15-minute markets.

- We tried 1.57 billion indicator rules on each. None beat the real market price.
- The 100 best rules from 2017 to 2021 do still predict direction slightly, but the price already includes it. On late 2026 markets they made 0.06 cents a share before costs and lost 2.14 cents after.
- Fourteen simple rules on 4,320 back-to-back 15-minute markets, such as buying the favourite or following the last window: none passed.
- In August 2026, settlement changed from a single price to a 60-second average. Backtests built on the old rule no longer match real results.

## 5. Very large searches

- 644 million settings on gold and three currency pairs. The few that looked good on 2016 to 2020 lost money or went flat afterwards.
- 7.7 billion three-condition rules on gold and Nasdaq. Nothing passed.

**Correction, 27 December 2026.** The three-condition searches counted overlapping signals as separate trades, which favoured rules with a few long clusters. To measure the damage, we hid a realistic edge in the hourly gold data, worth an annual Sharpe ratio of about 1.2. Across 800 tries, the search found it 0% of the time. So "nothing passed" there only rules out very large edges.

Tested as one of just 20 ideas, the same hidden edge was confirmed 79% to 88% of the time. We have built a corrected search and checked it against a separate recount of 300 rules with no differences. The full rerun has not been done yet.

`luck_test.py` shows the same problem on random prices. The best of 2,000 rules turns $10,000 into about $27,000 with nothing there to find. With a small real edge hidden in the prices, searching 2,000 ideas confirmed it 3% of the time and searching 20 confirmed it 28%. The experiment comes from [@imryven](https://x.com/imryven/status/2136170259040133551).

## 6. A cheap "instant funded" account

We read one firm's terms for its $39 account with a simulated $10,000 balance. Your best day can be at most 15% of your total profit, so you need at least seven winning days before any payout.

We then simulated a trader with no edge who stops each day at +$55. They were paid at least once in 25% to 39% of simulated years and collected $74 to $166 on average, but most collected nothing. That assumes the firm always pays. Run `instant_account.py`, and change the rules at the top to match any firm.

## 7. First release: does the previous hour help on gold?

None of 96 comparisons passed. The method is in [Protocol.md](Protocol.md) and the data in `flow.csv` and `masks.csv`. `audit.py` checks the counts.

## Mistakes we found in our own work

1. **Overlapping trades.** See the correction above.
2. **A clock error.** One free gold data source follows New York local time, not a fixed offset. In 61 of 101 months we checked, our times were an hour late. After the fix, a search that had 61 passes had 9, and all 9 lost money on later data.
3. **A pass mark that was too strict.** We demanded a profit every single year, and again without the three best trades. In simulations that rejected a genuinely good strategy (Sharpe ratio of 1) about 80% of the time.

## Data

Prices came from Exness, Dukascopy, HistData, Binance, Yahoo Finance and Cboe, plus public Polymarket data. Raw prices are not included because we do not have the right to share them. All of them can be downloaded free from the source.
