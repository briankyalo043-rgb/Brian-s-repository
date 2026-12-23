"""Run the backtest:  python run_backtest.py EURUSDm15.csv

VectorBT computes each trade's profit after costs. Results are reported in R
(multiples of the amount risked), with 1% of equity risked per trade.
"""
import argparse

import numpy as np
import pandas as pd
import vectorbt as vbt

from strategy import Params, find_trades


def load(path):
    df = pd.read_csv(path, parse_dates=["Date"], index_col="Date").sort_index()
    df = df[~df.index.duplicated()]
    if df.close.median() > 1000:  # the sample file stores EURUSD x 100000
        df[["open", "high", "low", "close"]] /= 100000
    return df


def r_multiples(trades, cost):
    """One VectorBT column per trade: row 0 is the entry, row 1 the exit."""
    n = len(trades)
    price = pd.DataFrame(np.vstack([trades.price, trades.exit]))
    size = np.vstack([trades.side, -trades.side]).astype(float)
    pf = vbt.Portfolio.from_orders(price, size=size, price=price, fixed_fees=cost / 2,
                                   init_cash=100.0, freq="15min")
    pnl = pf.total_profit().to_numpy()
    assert len(pnl) == n
    return pnl / trades.risk.to_numpy()


def summary(r, risk=0.01):
    if len(r) == 0:
        return {"trades": 0}
    equity = np.concatenate([[1.0], np.cumprod(1 + risk * r)])
    rng = np.random.default_rng(1)
    means = [rng.choice(r, len(r)).mean() for _ in range(2000)]
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {"trades": len(r), "win %": round(100 * (r > 0).mean(), 1),
            "mean R": round(r.mean(), 3), "95% range": f"{lo:.3f} to {hi:.3f}",
            "return %": round(100 * (equity[-1] - 1), 1),
            "max drawdown %": round(100 * (equity / np.maximum.accumulate(equity) - 1).min(), 1)}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("csv")
    a.add_argument("--cost-pips", type=float, default=1.0, help="spread + slippage, round trip")
    args = a.parse_args()
    df = load(args.csv)
    print(f"{len(df):,} bars, {df.index[0]:%Y-%m-%d} to {df.index[-1]:%Y-%m-%d}")
    rows = {}
    for entry in ("fvg", "ob"):
        t = find_trades(df, Params(entry=entry))
        print(f"{entry}: median stop {t.risk.median() * 1e4:.1f} pips")
        for label, cost in (("no costs", 0), (f"{args.cost_pips} pip", args.cost_pips)):
            r = r_multiples(t, cost * 1e-4)
            rows[f"{entry}, {label}, all"] = summary(r)
            if cost:
                late = (t.time >= "2019-01-01").to_numpy()
                rows[f"{entry}, {label}, to 2018"] = summary(r[~late])
                rows[f"{entry}, {label}, from 2019"] = summary(r[late])
    print(pd.DataFrame(rows).T.to_string())


if __name__ == "__main__":
    main()
