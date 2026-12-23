"""Mechanical version of STRATEGY_NOTES.md for 15-minute candles.

The notes leave room for judgement, so every choice made here is an assumption:
1H trend filter, 3-bar swing points, sweep, structure shift, FVG, limit entry,
stop beyond the order block, 2R target. News and session filters are not modelled.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Params:
    swing: int = 3          # bars each side that confirm a swing point
    mss_bars: int = 12      # bars allowed from sweep to structure shift
    order_bars: int = 12    # bars the limit order stays live
    reward: float = 2.0     # target in R
    buffer: float = 0.00005 # stop buffer (half a pip)
    entry: str = "fvg"      # "fvg" (gap midpoint) or "ob" (order block open)
    max_losses_per_day: int = 3  # 3 x 1% risk = the 3% daily limit


def swings(high, low, k):
    """Last swing high and low known at each bar (confirmed k bars late)."""
    w = 2 * k + 1
    # rolling() looks backwards, so test the bar that sits k bars ago
    mid_h, mid_l = high.shift(k), low.shift(k)
    hi = mid_h.where(mid_h == high.rolling(w).max())
    lo = mid_l.where(mid_l == low.rolling(w).min())
    return hi.ffill(), lo.ffill()


def hourly_trend(df, k):
    """+1 / -1 from the last 1H break of structure, using closed 1H bars only."""
    h1 = df.resample("1h").agg({"high": "max", "low": "min", "close": "last"}).dropna()
    sh, sl = swings(h1.high, h1.low, k)
    state = pd.Series(np.nan, index=h1.index)
    state[h1.close > sh.shift(1)] = 1
    state[h1.close < sl.shift(1)] = -1
    state = state.ffill().fillna(0)
    state.index = state.index + pd.Timedelta("1h")  # time the bar is complete
    closes = df.index + pd.Timedelta("15min")
    return state.reindex(closes, method="ffill").fillna(0).to_numpy()


def find_trades(df, p=Params()):
    """One position at a time. If a bar touches stop and target, assume the stop."""
    o, h, l, c = (df[x].to_numpy() for x in ("open", "high", "low", "close"))
    sh_s, sl_s = swings(df.high, df.low, p.swing)
    sh, sl = sh_s.shift(1).to_numpy(), sl_s.shift(1).to_numpy()
    trend = hourly_trend(df, p.swing)
    days = df.index.normalize()

    trades, losses = [], {}
    setup = order = pos = None
    for i in range(len(df)):
        if pos:
            d = pos["side"]
            exit_price = None
            if (d == 1 and l[i] <= pos["stop"]) or (d == -1 and h[i] >= pos["stop"]):
                gap = min if d == 1 else max
                exit_price = gap(pos["stop"], o[i]) if i > pos["i"] else pos["stop"]
            elif i > pos["i"] and ((d == 1 and h[i] >= pos["target"]) or (d == -1 and l[i] <= pos["target"])):
                exit_price = pos["target"]
            if exit_price is not None:
                trades.append({**pos, "exit": exit_price, "exit_time": df.index[i]})
                if d * (exit_price - pos["price"]) < 0:
                    losses[days[i]] = losses.get(days[i], 0) + 1
                pos = None
            continue

        if order:
            d = order["side"]
            if losses.get(days[i], 0) >= p.max_losses_per_day or i > order["expires"]:
                order = None
            elif (d == 1 and l[i] <= order["price"]) or (d == -1 and h[i] >= order["price"]):
                pos = {**order, "i": i, "time": df.index[i]}
                order = None
                # the fill bar can stop us out, but cannot pay the target
                if (d == 1 and l[i] <= pos["stop"]) or (d == -1 and h[i] >= pos["stop"]):
                    trades.append({**pos, "exit": pos["stop"], "exit_time": df.index[i]})
                    losses[days[i]] = losses.get(days[i], 0) + 1
                    pos = None
                continue
            else:
                continue

        if setup and i - setup["start"] > p.mss_bars:
            setup = None
        # new liquidity sweep in the direction of the 1H trend
        d = int(trend[i])
        if d == 1 and l[i] < sl[i] < c[i]:
            setup = {"side": 1, "start": i, "level": sh[i]}
        elif d == -1 and h[i] > sh[i] > c[i]:
            setup = {"side": -1, "start": i, "level": sl[i]}
        if not setup or i <= setup["start"] + 1:
            continue
        d, s = setup["side"], setup["start"]
        if not d * (c[i] - setup["level"]) > 0:  # no structure shift yet
            continue
        order = _order(o, h, l, c, s, i, d, p)
        setup = None
    return pd.DataFrame(trades)


def _order(o, h, l, c, s, i, d, p):
    """Limit order from the latest FVG between the sweep and the shift."""
    for j in range(i, s + 1, -1):
        near, far = (l[j], h[j - 2]) if d == 1 else (h[j], l[j - 2])
        if d * (near - far) <= 0:
            continue
        # order block: last opposite candle before the gap's middle candle
        ob = next((k for k in range(j - 2, max(s - 3, -1), -1) if d * (c[k] - o[k]) < 0), None)
        if ob is None:
            return None
        price = (near + far) / 2 if p.entry == "fvg" else o[ob]
        stop = (l[ob] if d == 1 else h[ob]) - d * p.buffer
        risk = d * (price - stop)
        if risk <= 0 or d * (c[i] - price) <= 0:
            return None
        return {"side": d, "price": price, "stop": stop, "risk": risk,
                "target": price + d * p.reward * risk, "expires": i + p.order_bars}
    return None
