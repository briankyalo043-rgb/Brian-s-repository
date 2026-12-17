"""Unit-linked profit testing, done the way the IFoA CM1 course lays it out.

The flow for each policy year t = 1..n, per policy in force at the start
of the year:

Unit fund
    allocated units (bid value) = P * alloc_t * (1 - bid/offer spread)
    take off any policy fee
    grow at the unit growth rate
    take off the annual management charge (AMC) at the end of the year

Non-unit fund
    + unallocated premium   (P minus the bid value of what got allocated)
    + policy fee
    - expenses
    + interest on the above at the non-unit rate
    + management charge
    - extra cost of death benefit over the unit fund
    + surrender penalties kept
    = profit vector entry PRO_t

Then the profit signature is PRO_t weighted by the chance the policy is
still in force at the start of year t, and the NPV discounts that at the
risk discount rate. Negative non-unit cash flows from year 2 onwards can
be zeroised by holding non-unit reserves.

Decrement order: deaths spread over the year (claims paid at the end),
withdrawals only at the end of the year among survivors. Nobody withdraws
at the end of the final year, they mature instead.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Union

from .interest import irr as _irr
from .mortality import LifeTable

Rate = Union[float, Sequence[float]]


def _per_year(value: Rate, n: int, name: str) -> List[float]:
    if isinstance(value, (int, float)):
        return [float(value)] * n
    out = [float(v) for v in value]
    if len(out) < n:
        # repeat the last value, so [0.5, 1.0] means 50% in year 1 then 100% after
        if not out:
            raise ValueError(f"{name} can't be empty")
        out += [out[-1]] * (n - len(out))
    return out[:n]


@dataclass
class UnitLinkedPolicy:
    """The product design.

    allocation, surrender_penalty: a single number, or one number per year.
    A shorter list repeats its last value for the rest of the term.

    Death benefit = max(death_benefit_multiple * unit fund, minimum_death_benefit).
    So 1.1 gives "110% of the bid value of units" and
    minimum_death_benefit=50_000 gives "the greater of the fund and 50,000".
    """

    term: int
    premium: float
    allocation: Rate = 1.0
    bid_offer_spread: float = 0.05
    management_charge: float = 0.01
    policy_fee: float = 0.0
    death_benefit_multiple: float = 1.0
    minimum_death_benefit: float = 0.0
    surrender_penalty: Rate = 0.0

    def __post_init__(self) -> None:
        if self.term < 1:
            raise ValueError("term must be at least 1 year")
        if self.premium <= 0:
            raise ValueError("premium must be positive")
        if not 0 <= self.bid_offer_spread < 1:
            raise ValueError("bid/offer spread must be between 0 and 1")


@dataclass
class ProfitTestBasis:
    """The assumptions.

    mortality: a flat q, a list of q's (one per policy year), or a LifeTable
    together with entry_age.

    Expenses: initial_expense and initial_expense_pct (of premium) hit year 1.
    renewal_expense and renewal_expense_pct hit years 2 onwards, and the fixed
    part inflates at expense_inflation a year from outset, so the year t
    renewal expense is renewal_expense * (1 + inflation)^(t - 1).
    """

    unit_growth: float
    non_unit_interest: float
    risk_discount_rate: float
    mortality: Union[float, Sequence[float], LifeTable] = 0.0
    entry_age: Optional[int] = None
    lapse: Rate = 0.0
    initial_expense: float = 0.0
    initial_expense_pct: float = 0.0
    renewal_expense: float = 0.0
    renewal_expense_pct: float = 0.0
    expense_inflation: float = 0.0
    reserve_interest: Optional[float] = None

    def qx(self, n: int) -> List[float]:
        if isinstance(self.mortality, LifeTable):
            if self.entry_age is None:
                raise ValueError("entry_age is needed when mortality is a LifeTable")
            return [self.mortality.q(self.entry_age + t) for t in range(n)]
        return _per_year(self.mortality, n, "mortality")


@dataclass
class YearRow:
    year: int
    fund_start: float
    allocated: float
    management_charge: float
    fund_end: float
    unallocated_premium: float
    policy_fee: float
    expenses: float
    interest: float
    death_cost: float
    surrender_profit: float
    profit: float
    reserve_start: float = 0.0
    reserve_end: float = 0.0
    profit_after_reserves: float = 0.0
    in_force: float = 1.0
    signature: float = 0.0
    q: float = 0.0
    w: float = 0.0


@dataclass
class ProfitTestResult:
    rows: List[YearRow]
    premium: float
    risk_discount_rate: float
    zeroised: bool
    npv: float
    epv_premiums: float
    profit_margin: float
    irr: Optional[float]
    discounted_payback: Optional[int]
    notes: List[str] = field(default_factory=list)

    @property
    def profit_vector(self) -> List[float]:
        return [r.profit_after_reserves for r in self.rows]

    @property
    def profit_signature(self) -> List[float]:
        return [r.signature for r in self.rows]

    def as_dicts(self) -> List[dict]:
        return [dict(vars(r)) for r in self.rows]

    def to_text(self, decimals: int = 2) -> str:
        """A plain text report, the kind you'd paste into an exam answer to check your working."""
        f = f"{{:>12,.{decimals}f}}"
        head_unit = ("yr", "fund start", "allocated", "AMC", "fund end")
        head_nu = ("yr", "unalloc", "expenses", "interest", "AMC", "death cost", "surr profit", "PRO_t")
        lines = ["UNIT FUND (per policy in force at start of year)"]
        lines.append(f"{head_unit[0]:>3}" + "".join(f"{h:>12}" for h in head_unit[1:]))
        for r in self.rows:
            lines.append(
                f"{r.year:>3}"
                + "".join(f.format(v) for v in (r.fund_start, r.allocated, r.management_charge, r.fund_end))
            )
        lines.append("")
        lines.append("NON-UNIT FUND (per policy in force at start of year)")
        lines.append(f"{head_nu[0]:>3}" + "".join(f"{h:>12}" for h in head_nu[1:]))
        for r in self.rows:
            vals = (
                r.unallocated_premium + r.policy_fee,
                r.expenses,
                r.interest,
                r.management_charge,
                r.death_cost,
                r.surrender_profit,
                r.profit,
            )
            lines.append(f"{r.year:>3}" + "".join(f.format(v) for v in vals))
        lines.append("")
        title = "PROFIT VECTOR AND SIGNATURE" + (" (after zeroising)" if self.zeroised else "")
        lines.append(title)
        cols = ("yr", "reserve b/f", "reserve c/f", "profit", "in force", "signature")
        lines.append(f"{cols[0]:>3}" + "".join(f"{c:>12}" for c in cols[1:]))
        for r in self.rows:
            lines.append(
                f"{r.year:>3}"
                + f.format(r.reserve_start)
                + f.format(r.reserve_end)
                + f.format(r.profit_after_reserves)
                + f"{r.in_force:>12.6f}"
                + f.format(r.signature)
            )
        lines.append("")
        lines.append(f"NPV at {self.risk_discount_rate:.2%} risk discount rate: {self.npv:,.{decimals}f}")
        lines.append(f"EPV of premiums:   {self.epv_premiums:,.{decimals}f}")
        lines.append(f"Profit margin:     {self.profit_margin:.4%}")
        lines.append("IRR:               " + ("n/a" if self.irr is None else f"{self.irr:.4%}"))
        lines.append(
            "Discounted payback: "
            + ("never within term" if self.discounted_payback is None else f"year {self.discounted_payback}")
        )
        for note in self.notes:
            lines.append(f"note: {note}")
        return "\n".join(lines)


def profit_test(policy: UnitLinkedPolicy, basis: ProfitTestBasis, *, zeroise: bool = False) -> ProfitTestResult:
    """Run a unit-linked profit test. See the module docstring for the mechanics."""
    n = policy.term
    P = policy.premium
    alloc = _per_year(policy.allocation, n, "allocation")
    penalty = _per_year(policy.surrender_penalty, n, "surrender_penalty")
    q = basis.qx(n)
    w = _per_year(basis.lapse, n, "lapse")
    w[-1] = 0.0  # everyone left at the end of the term matures
    i_nu = basis.non_unit_interest
    i_res = basis.reserve_interest if basis.reserve_interest is not None else i_nu
    notes: List[str] = []

    rows: List[YearRow] = []
    fund = 0.0
    for t in range(1, n + 1):
        k = t - 1
        # ----- unit fund -----
        fund_start = fund
        allocated = P * alloc[k] * (1.0 - policy.bid_offer_spread)
        after_fee = fund_start + allocated - policy.policy_fee
        if after_fee < 0:
            notes.append(f"year {t}: policy fee is bigger than the fund, fund floored at 0")
            after_fee = 0.0
        grown = after_fee * (1.0 + basis.unit_growth)
        amc = grown * policy.management_charge
        fund = grown - amc

        # ----- non-unit fund -----
        unallocated = P - allocated
        if t == 1:
            expenses = basis.initial_expense + basis.initial_expense_pct * P
        else:
            expenses = (
                basis.renewal_expense * (1.0 + basis.expense_inflation) ** (t - 1)
                + basis.renewal_expense_pct * P
            )
        start_cash = unallocated + policy.policy_fee - expenses
        interest = start_cash * i_nu
        death_benefit = max(policy.death_benefit_multiple * fund, policy.minimum_death_benefit)
        death_cost = q[k] * (death_benefit - fund)
        surrender_profit = (1.0 - q[k]) * w[k] * penalty[k] * fund
        profit = start_cash + interest + amc - death_cost + surrender_profit

        rows.append(
            YearRow(
                year=t,
                fund_start=fund_start,
                allocated=allocated,
                management_charge=amc,
                fund_end=fund,
                unallocated_premium=unallocated,
                policy_fee=policy.policy_fee,
                expenses=expenses,
                interest=interest,
                death_cost=death_cost,
                surrender_profit=surrender_profit,
                profit=profit,
                q=q[k],
                w=w[k],
            )
        )

    # ----- zeroising with non-unit reserves -----
    survive = [(1.0 - q[k]) * (1.0 - w[k]) for k in range(n)]  # p for year k+1
    reserve = [0.0] * (n + 1)  # reserve[t] held at time t per policy in force then
    if zeroise:
        for t in range(n, 1, -1):  # years n down to 2; year 1 can't be zeroised
            r = rows[t - 1]
            needed = (survive[t - 1] * reserve[t] - r.profit) / (1.0 + i_res)
            reserve[t - 1] = max(0.0, needed)

    in_force = 1.0
    disc = 1.0 / (1.0 + basis.risk_discount_rate)
    npv = 0.0
    epv_prem = 0.0
    running_npv: List[float] = []
    for t, r in enumerate(rows, start=1):
        r.reserve_start = reserve[t - 1]
        r.reserve_end = reserve[t]
        r.profit_after_reserves = r.profit + (1.0 + i_res) * reserve[t - 1] - survive[t - 1] * reserve[t]
        r.in_force = in_force
        r.signature = in_force * r.profit_after_reserves
        npv += r.signature * disc ** t
        epv_prem += in_force * P * disc ** (t - 1)
        running_npv.append(npv)
        in_force *= survive[t - 1]

    # discounted payback: first year after which the running NPV stays at or above 0
    payback: Optional[int] = None
    for t in range(1, n + 1):
        if all(val >= 0 for val in running_npv[t - 1:]):
            payback = t
            break

    sig = [r.signature for r in rows]
    irr_value = _irr([0.0] + sig) if any(s < 0 for s in sig) and any(s > 0 for s in sig) else None

    return ProfitTestResult(
        rows=rows,
        premium=P,
        risk_discount_rate=basis.risk_discount_rate,
        zeroised=zeroise,
        npv=npv,
        epv_premiums=epv_prem,
        profit_margin=npv / epv_prem,
        irr=irr_value,
        discounted_payback=payback,
        notes=notes,
    )
