"""Compound interest basics.

Discount factors, rate conversions, annuities certain, present values and IRR.
Everything here is plain Python, no numpy needed.
"""

from __future__ import annotations

import math
from typing import Optional, Sequence


def _check_rate(i: float) -> None:
    if i <= -1:
        raise ValueError(f"interest rate must be greater than -100%, got {i}")


def v(i: float) -> float:
    """One-year discount factor, v = 1 / (1 + i)."""
    _check_rate(i)
    return 1.0 / (1.0 + i)


def d(i: float) -> float:
    """Effective annual rate of discount, d = i / (1 + i)."""
    _check_rate(i)
    return i / (1.0 + i)


def delta(i: float) -> float:
    """Force of interest, delta = ln(1 + i)."""
    _check_rate(i)
    return math.log1p(i)


def nominal_interest(i: float, p: int) -> float:
    """i^(p): nominal interest rate convertible p times a year."""
    _check_rate(i)
    return p * ((1.0 + i) ** (1.0 / p) - 1.0)


def nominal_discount(i: float, p: int) -> float:
    """d^(p): nominal discount rate convertible p times a year."""
    _check_rate(i)
    return p * (1.0 - (1.0 + i) ** (-1.0 / p))


def effective_from_nominal(i_p: float, p: int) -> float:
    """Turn a nominal rate i^(p) back into an effective annual rate."""
    return (1.0 + i_p / p) ** p - 1.0


def annuity_certain(n: float, i: float, *, due: bool = False, p: int = 1) -> float:
    """Present value of an annuity certain paying 1 a year for n years.

    due=False gives a_n (payments in arrear), due=True gives ä_n (in advance).
    p splits the yearly 1 into p equal instalments, so p=12 gives a_n^(12).
    """
    _check_rate(i)
    if n < 0:
        raise ValueError("term n can't be negative")
    if i == 0:
        return float(n)
    vn = (1.0 + i) ** (-n)
    denom = nominal_discount(i, p) if due else nominal_interest(i, p)
    return (1.0 - vn) / denom


def accumulated_annuity_certain(n: float, i: float, *, due: bool = False, p: int = 1) -> float:
    """Accumulated value s_n (or s-double-dot_n when due=True)."""
    return annuity_certain(n, i, due=due, p=p) * (1.0 + i) ** n


def increasing_annuity(n: int, i: float, *, due: bool = False) -> float:
    """(Ia)_n or (Iä)_n: payments of 1, 2, ..., n."""
    _check_rate(i)
    if i == 0:
        return n * (n + 1) / 2.0
    a_due = annuity_certain(n, i, due=True)
    top = a_due - n * (1.0 + i) ** (-n)
    return top / (d(i) if due else i)


def present_value(
    cashflows: Sequence[float],
    i: float,
    times: Optional[Sequence[float]] = None,
) -> float:
    """Discount a list of cash flows at rate i.

    If times isn't given, cash flow k is assumed to happen at time k
    (so the first one is at time 0 and isn't discounted).
    """
    _check_rate(i)
    if times is None:
        times = range(len(cashflows))
    if len(times) != len(cashflows):
        raise ValueError("cashflows and times need to be the same length")
    return sum(cf * (1.0 + i) ** (-t) for cf, t in zip(cashflows, times))


def irr(
    cashflows: Sequence[float],
    times: Optional[Sequence[float]] = None,
    *,
    low: float = -0.99,
    high: float = 10.0,
    tol: float = 1e-10,
) -> Optional[float]:
    """Internal rate of return by bisection.

    Returns None when the NPV doesn't change sign between low and high,
    which usually means there's no sensible IRR (all profits positive,
    or the project never pays back).
    """
    f_low = present_value(cashflows, low, times)
    f_high = present_value(cashflows, high, times)
    if f_low == 0:
        return low
    if f_high == 0:
        return high
    if f_low * f_high > 0:
        return None
    for _ in range(300):
        mid = (low + high) / 2.0
        f_mid = present_value(cashflows, mid, times)
        if abs(f_mid) < tol or (high - low) / 2.0 < tol:
            return mid
        if f_low * f_mid < 0:
            high, f_high = mid, f_mid
        else:
            low, f_low = mid, f_mid
    return (low + high) / 2.0
