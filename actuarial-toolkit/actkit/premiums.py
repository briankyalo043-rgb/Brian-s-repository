"""Premiums and reserves for conventional (non-linked) contracts.

All premiums are level, paid annually in advance (or m-thly for net premiums),
and set with the equivalence principle: EPV of premiums = EPV of benefits + expenses.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .life import LifeBasis


@dataclass(frozen=True)
class Expenses:
    """Expense basis for gross premiums.

    initial            fixed amount at outset
    initial_pct        % of the first premium
    renewal            fixed amount at the start of each year from year 2
    renewal_pct        % of each premium from year 2
    claim              fixed amount on each claim (death or maturity)
    """

    initial: float = 0.0
    initial_pct: float = 0.0
    renewal: float = 0.0
    renewal_pct: float = 0.0
    claim: float = 0.0


def net_premium(
    basis: LifeBasis,
    x: int,
    *,
    benefit: str = "endowment",
    n: Optional[int] = None,
    sum_assured: float = 1.0,
    premium_term: Optional[int] = None,
    m: int = 1,
    immediate_claims: bool = False,
) -> float:
    """Annual net premium (total per year if m > 1).

    premium_term defaults to the policy term, or whole of life for a
    whole life policy.
    """
    epv_benefit = sum_assured * basis.benefit(benefit, x, n, immediate_claims=immediate_claims)
    pt = premium_term if premium_term is not None else n
    return epv_benefit / basis.annuity_due(x, pt, m=m)


def gross_premium(
    basis: LifeBasis,
    x: int,
    *,
    benefit: str = "endowment",
    n: Optional[int] = None,
    sum_assured: float = 1.0,
    expenses: Expenses = Expenses(),
    premium_term: Optional[int] = None,
    immediate_claims: bool = False,
) -> float:
    """Annual gross premium, paid in advance, from the equivalence principle.

        P * ä = S*A + claim*A + I + I%*P + R*(ä - 1) + R%*P*(ä - 1)

    The expense annuity runs for the premium term.
    """
    a = basis.benefit(benefit, x, n, immediate_claims=immediate_claims)
    pt = premium_term if premium_term is not None else n
    ann = basis.annuity_due(x, pt)
    top = sum_assured * a + expenses.claim * a + expenses.initial + expenses.renewal * (ann - 1.0)
    bottom = ann - expenses.initial_pct - expenses.renewal_pct * (ann - 1.0)
    if bottom <= 0:
        raise ValueError("expense loadings eat the whole premium, check the expense basis")
    return top / bottom


def net_premium_reserve(
    basis: LifeBasis,
    x: int,
    t: int,
    *,
    benefit: str = "endowment",
    n: Optional[int] = None,
    sum_assured: float = 1.0,
    premium_term: Optional[int] = None,
    immediate_claims: bool = False,
) -> float:
    """Prospective net premium reserve tV just before the premium due at time t.

    Uses the net premium worked out at entry age x on the same basis.
    """
    if t < 0:
        raise ValueError("t can't be negative")
    pt = premium_term if premium_term is not None else n
    if n is not None and t >= n:
        pays_on_survival = benefit.replace("-", "_") in ("endowment", "pure_endowment")
        return sum_assured if (pays_on_survival and t == n) else 0.0

    p = net_premium(
        basis, x, benefit=benefit, n=n, sum_assured=sum_assured,
        premium_term=pt, immediate_claims=immediate_claims,
    )
    remaining = None if n is None else n - t
    epv_benefit = sum_assured * basis.benefit(benefit, x + t, remaining, immediate_claims=immediate_claims)
    if pt is None:
        prem_left = None
    else:
        prem_left = max(pt - t, 0)
    epv_prem = 0.0 if prem_left == 0 else p * basis.annuity_due(x + t, prem_left)
    return epv_benefit - epv_prem
