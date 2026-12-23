import numpy as np
import pandas as pd

from strategy import Params, find_trades
from run_backtest import r_multiples


def candles(n=20000, seed=7):
    rng = np.random.default_rng(seed)
    close = 1.1 + rng.normal(0, 0.0006, n).cumsum()
    open_ = np.r_[close[0], close[:-1]] + rng.normal(0, 0.0001, n)
    high = np.maximum(open_, close) + rng.exponential(0.0003, n)
    low = np.minimum(open_, close) - rng.exponential(0.0003, n)
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close},
                        index=pd.date_range("2020-01-01", periods=n, freq="15min"))


def test_no_lookahead():
    """Cutting off the future must not change any trade already closed."""
    df = candles()
    for entry in ("fvg", "ob"):
        full = find_trades(df, Params(entry=entry))
        for cut in (5001, 9999, 14002):
            part = find_trades(df.iloc[:cut], Params(entry=entry))
            done = full[full.exit_time <= df.index[cut - 1]]
            pd.testing.assert_frame_equal(part.reset_index(drop=True), done.reset_index(drop=True))


def test_levels_and_r():
    t = find_trades(candles())
    assert len(t) > 20
    assert (t.side * (t.price - t.stop) > 0).all()
    assert np.allclose(t.side * (t.target - t.price), 2 * t.risk)
    expected = t.side * (t.exit - t.price) / t.risk
    assert np.allclose(r_multiples(t, 0), expected)
    assert (r_multiples(t, 0.0001) < expected).all()
