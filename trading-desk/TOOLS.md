# Trading and market tools

A reading list collected from TikTok posts, December 2026. **None has been installed or tested here.** A listing is not an endorsement. [DESK_RULES.md](DESK_RULES.md) applies to all of them: auto mode stays off, and no agent gets a key with withdrawal rights, a seed phrase or a private key.

## Research and data
| Tool | What it is | Watch out |
|---|---|---|
| [FinceptTerminal](https://github.com/Fincept-Corporation/FinceptTerminal) | Desktop market terminal with analytics and AI agents | AGPL-3.0. You bring your own data sources. There is a paid Enterprise version, so "same as Bloomberg for $0" overstates it |
| [Kronos](https://github.com/shiyu-coder/Kronos) | Forecasting model for market candles | Its pipeline is a demonstration, not a ready trading system. MIT |

## Backtesting and engines
The tier is one creator's opinion (Indigo Lee), not a test.

| Tool | What it is | Tier | Watch out |
|---|---|---|---|
| [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) | Backtesting and live trading engine | S | LGPL-3.0. Steeper to learn |
| [HftBacktest](https://github.com/nkaz001/hftbacktest) | High-frequency backtesting | A | Needs detailed order book data |
| [VectorBT](https://github.com/polakowo/vectorbt) | Fast backtesting in Python | C | Commons Clause: not for resale |
| [TensorTrade](https://github.com/tensortrade-org/tensortrade) | Reinforcement learning agents | D | Compare against buy-and-hold |

## Prediction markets
| Tool | What it is | Watch out |
|---|---|---|
| [KalshiMarketMaker](https://github.com/rodlaf/KalshiMarketMaker) | Market-making bot (tier A in the same video) | Places real orders. Dry run first. Check Kalshi is open to you from Kenya |

## Agents that can trade
Study in paper or research mode only.

| Tool | What it is | Watch out |
|---|---|---|
| [Vibe-Trading](https://github.com/HKUDS/Vibe-Trading) | Multi-agent research, backtests and paper trading | Can also connect to brokers. MIT |
| [AutoHedge](https://github.com/The-Swarm-Corporation/AutoHedge) | Four agents that analyse, size and execute | Built to trade on its own, and I found no paper mode in its README. MIT |

## Suggested order
1. Backtest the [strategy notes](STRATEGY_NOTES.md) with one engine.
2. Paper trade the result.
3. Only then look at anything that places orders.
