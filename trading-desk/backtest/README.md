# Backtest: order blocks and fair value gaps

**Result: no edge shown after costs. Do not trade this with real money.**

## Run it
    pip install -r requirements.txt
    bash get_data.sh
    python run_backtest.py data/EURUSD/EURUSDm15.csv
    python -m pytest -q

## Result (23 December 2026)
EURUSD 15m, November 2012 to March 2022, 1% risk per trade, 2R target.

| Entry | Cost | Trades | Win % | Mean R (95% range) | Return | Max drawdown |
|---|---|---|---|---|---|---|
| FVG midpoint | none | 781 | 36.5 | +0.095 (-0.009 to 0.198) | +93% | -25% |
| FVG midpoint | 1 pip | 781 | 36.5 | -0.051 (-0.155 to 0.051) | -38% | -45% |
| Order block open | none | 563 | 31.4 | -0.057 (-0.169 to 0.055) | -31% | -42% |
| Order block open | 1 pip | 563 | 31.4 | -0.325 (-0.439 to -0.214) | -85% | -86% |

Stops are tight (median 8.9 pips for FVG entries, 4.9 for order blocks), so costs take a large share of each R.

## Sensitivity
When a candle fills the order and also touches the stop, the test counts a loss. That hit 8% of FVG and 24% of order block trades. Dropping all of those trades (an unrealistic best case, using hindsight) gives +0.052R and -0.007R after costs. Both ranges still include zero.

## Limits
- The data is a free third-party sample. Its source, time zone and price type are unverified.
- The rules are one mechanical reading of the notes. No news or session filter.
- Forex only. Says nothing about memecoins, perps or prediction markets.
- VectorBT computes trade profit after costs. The fill logic is in `strategy.py`, and the equity curve is compounded from R.
- Changing rules until this data looks good would overfit. Test changes on data not used to choose them.
