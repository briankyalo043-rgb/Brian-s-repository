"""actkit: actuarial maths for IFoA students, in plain Python."""

from .interest import (
    accumulated_annuity_certain,
    annuity_certain,
    d,
    delta,
    effective_from_nominal,
    increasing_annuity,
    irr,
    nominal_discount,
    nominal_interest,
    present_value,
    v,
)
from .life import LifeBasis
from .mortality import AM92_PARAMS, LifeTable, am92, am92_mu
from .premiums import Expenses, gross_premium, net_premium, net_premium_reserve
from .profit_test import ProfitTestBasis, ProfitTestResult, UnitLinkedPolicy, profit_test

__version__ = "0.1.0"

__all__ = [
    "AM92_PARAMS",
    "Expenses",
    "LifeBasis",
    "LifeTable",
    "ProfitTestBasis",
    "ProfitTestResult",
    "UnitLinkedPolicy",
    "accumulated_annuity_certain",
    "am92",
    "am92_mu",
    "annuity_certain",
    "d",
    "delta",
    "effective_from_nominal",
    "gross_premium",
    "increasing_annuity",
    "irr",
    "net_premium",
    "net_premium_reserve",
    "nominal_discount",
    "nominal_interest",
    "present_value",
    "profit_test",
    "v",
]
