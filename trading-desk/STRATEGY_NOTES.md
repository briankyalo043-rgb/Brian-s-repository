# Strategy notes: order blocks, fair value gaps, loss control

Study notes in my own words. **First [backtest](backtest/) on EURUSD showed no edge after costs.** The sources are about forex, so nothing here is shown to work on memecoins, perps or prediction markets. [DESK_RULES.md](DESK_RULES.md) wins over anything on this page.

## Before entry
1. On 1H or higher, mark the trend, key levels and the liquidity price is likely heading for.
2. Wait for a sweep of an old high or low.
3. Wait for a market structure shift (5M or 15M).
4. Look for a strong move that leaves a fair value gap (FVG).

Skip if there is no sweep, no key level, no gap, weak candle closes or choppy price.

## Terms
- **Bullish order block:** the last down candle before a move up, confirmed by a body close above its high.
- **Bearish order block:** the last up candle before a move down, confirmed by a body close below its low.
- **FVG:** three candles where the wicks of candles 1 and 3 do not overlap. Its midpoint is a useful level.

## Entry and exit
- Limit order at the order block open, or inside the FVG (3M or 5M).
- Stop below the block's low for buys, above its high for sells. (The order block source says "low" for sells, which looks like an error.)
- Aim for at least 2R.

## Loss control
- Follow the size, leverage and daily limits in DESK_RULES.md.
- Never widen a stop. Do not overtrade or trade out of boredom.
- One market at a time, in short focused sessions.
- Paper trade and log 100 trades before going live small.

## Review
Expectancy = (win rate x average win) - (loss rate x average loss), after spread and fees.
At 2R the break-even win rate is 33.3% before costs. A big target alone is not an edge.

## Sources
- Jimmy Young, *45 Ways to Avoid Losing Money Trading FOREX*
- @AlberuniTrader, *Order Blocks* and *Fair Value Gaps*

The paper-trading step, the news rule and the expectancy check are my additions or differ from Young, who favours trading the news and dislikes demo accounts.
