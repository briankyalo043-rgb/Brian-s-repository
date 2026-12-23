# Dynamic Grid Trading (arXiv 2506.11921)
Chen, Chen and Jang (National Taiwan University), June 2025. [Paper](https://arxiv.org/abs/2506.11921) | [Authors' code](https://github.com/colachenkc/Dynamic-Grid-Trading)

## Idea
A normal spot grid has about zero expected profit under a 50-50, no-fee model. DGT resets the grid around the new price when it breaks out. After a downside break it keeps the coins.

## Reported (BTC and ETH, 1-minute data, Jan 2021 to Jul 2024)
IRR up to 60-70% at best. BTC: higher return and lower drawdown than buy-and-hold. ETH: return not much higher, drawdown about 50% vs 80%.

## Cautions
- One period in a strong crypto uptrend. No out-of-sample test seen.
- Keeping coins after a downside break means exposure builds in a falling market.
- Binance prices with an OKX fee (0.08%).
- Code, by reading only (not run): `dgt_backtest.py` passes `max_price` to `handle_down_break` and `settle_last_grid_segment`, which do not accept it, so it should fail with TypeError.
- Code builds evenly spaced (arithmetic) levels while the paper describes a geometric grid.
- "IRR" is computed as a compound growth rate on all money put in, not a cash-flow IRR.

## Before using
Re-implement, include slippage, test on newer data, paper trade. Keep within DESK_RULES.md.
