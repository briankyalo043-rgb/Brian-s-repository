# Desk rules

Confirmed 2026-12-14. Claude Code reads this before any trade talk. A rule may be made tighter without asking, never looser.

**Auto mode: off**

## Per trade
- Max loss per trade: **1% of the account**, measured at the stop. On Polymarket the whole stake counts.
- Every order has a stop when it is placed.
- Size comes from the stop: `size = account x risk% / stop distance` (check with `python examples/risk_calc.py`).
- Max leverage: **3x**.
- The stop must sit well before liquidation.

## Per day
- Daily loss limit: **3% of the account**. Hit it and no new trades until tomorrow.
- Max open positions: **3**. Max in one coin: **1**.

## Memecoins
- Max per coin: **0.5% of the account**.
- Every buy passes `checklists/rug-and-scam.md` first.
- Decide take-profit levels before the buy.

## Still to decide
- After ___ losses in a row, halve the size for the next 10 trades.
- At most ___ rule changes per weekly review.

## Never
- Move a stop further away.
- Add to a loser.
- Trade in the 15 minutes around big US data (CPI, jobs, FOMC) unless the strategy is built for it.
- Give an agent a key with withdrawal rights, a seed phrase or a private key.
- Turn a rule off "just for this trade".

## Kill switch
- `stop`: no new trades, open positions keep their stops.
- `flat`: close everything now.
- `kill`: flat, then switch every routine off.

---
Adapted from `checklists/risk-rules.md` in [blsssdsavip/ai-trading-desk](https://github.com/blsssdsavip/ai-trading-desk), CC BY 4.0.
