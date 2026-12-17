"""Life contingencies on a (table, interest rate) basis.

Notation follows the IFoA CM1 course as closely as Python allows:

    basis = LifeBasis(am92(), 0.04)
    basis.annuity_due(60)              # ä_60
    basis.annuity_due(40, n=25)        # ä_40:25
    basis.annuity_due(60, m=12)        # ä_60^(12), Woolhouse approximation
    basis.whole_life(40)               # A_40
    basis.term_assurance(40, 20)       # A^1_40:20
    basis.endowment_assurance(40, 20)  # A_40:20
    basis.pure_endowment(40, 20)       # 20E40

Death benefits are paid at the end of the year of death unless you pass
immediate_claims=True, which uses the usual (1 + i)^0.5 adjustment.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .mortality import LifeTable


@dataclass(frozen=True)
class LifeBasis:
    table: LifeTable
    i: float

    def __post_init__(self) -> None:
        if self.i <= -1:
            raise ValueError("interest rate must be greater than -100%")

    # ---------- helpers ----------

    @property
    def v(self) -> float:
        return 1.0 / (1.0 + self.i)

    @property
    def d(self) -> float:
        return self.i / (1.0 + self.i)

    def _term(self, x: int, n: Optional[int]) -> int:
        """Turn n=None (whole of life) into the number of years left in the table."""
        left = self.table.max_age + 1 - x
        if n is None:
            return left
        if n < 0:
            raise ValueError("term can't be negative")
        return n

    def _claims(self, immediate: bool) -> float:
        return (1.0 + self.i) ** 0.5 if immediate else 1.0

    # ---------- pure endowment ----------

    def pure_endowment(self, x: int, n: int) -> float:
        """nEx = v^n * npx."""
        return self.v ** n * self.table.tpx(n, x)

    # ---------- annuities ----------

    def annuity_due(self, x: int, n: Optional[int] = None, *, m: int = 1, deferred: int = 0) -> float:
        """ä_x, or ä_x:n if n is given. m > 1 pays m-thly (Woolhouse, two terms).

        deferred=u gives u|ä_x:n, the same annuity starting u years from now.
        """
        if deferred:
            return self.pure_endowment(x, deferred) * self.annuity_due(x + deferred, n, m=m)
        n = self._term(x, n)
        v = self.v
        tbl = self.table
        lx = tbl.l(x)
        if lx == 0:
            return 0.0
        value = sum(v ** k * tbl.l(x + k) / lx for k in range(n))
        if m > 1:
            value -= (m - 1) / (2.0 * m) * (1.0 - self.pure_endowment(x, n))
        return value

    def annuity_immediate(self, x: int, n: Optional[int] = None, *, m: int = 1, deferred: int = 0) -> float:
        """a_x or a_x:n, payments in arrear. Uses a^(m) = ä^(m) - (1/m)(1 - nEx)."""
        if deferred:
            return self.pure_endowment(x, deferred) * self.annuity_immediate(x + deferred, n, m=m)
        n_ = self._term(x, n)
        return self.annuity_due(x, n_, m=m) - (1.0 / m) * (1.0 - self.pure_endowment(x, n_))

    # ---------- assurances ----------

    def term_assurance(self, x: int, n: int, *, immediate_claims: bool = False) -> float:
        """A^1_x:n, 1 paid at the end of the year of death if death happens within n years."""
        v = self.v
        tbl = self.table
        value = sum(v ** (k + 1) * tbl.deferred_q(k, 1, x) for k in range(n))
        return value * self._claims(immediate_claims)

    def whole_life(self, x: int, *, immediate_claims: bool = False) -> float:
        """A_x, 1 paid at the end of the year of death whenever it happens."""
        return self.term_assurance(x, self._term(x, None), immediate_claims=immediate_claims)

    def endowment_assurance(self, x: int, n: int, *, immediate_claims: bool = False) -> float:
        """A_x:n, 1 paid on death within n years or on survival to n."""
        return self.term_assurance(x, n, immediate_claims=immediate_claims) + self.pure_endowment(x, n)

    def deferred_assurance(self, x: int, u: int, n: Optional[int] = None, *, immediate_claims: bool = False) -> float:
        """u|A_x (or u|A^1_x:n): cover starts u years from now."""
        later = self.table.max_age + 1 - (x + u)
        n = later if n is None else n
        return self.pure_endowment(x, u) * self.term_assurance(x + u, n, immediate_claims=immediate_claims)

    def benefit(self, kind: str, x: int, n: Optional[int] = None, *, immediate_claims: bool = False) -> float:
        """EPV of 1 for kind in {'whole_life', 'term', 'endowment', 'pure_endowment'}."""
        kind = kind.lower().replace("-", "_").replace(" ", "_")
        if kind == "whole_life":
            return self.whole_life(x, immediate_claims=immediate_claims)
        if n is None:
            raise ValueError(f"{kind} needs a term n")
        if kind == "term":
            return self.term_assurance(x, n, immediate_claims=immediate_claims)
        if kind == "endowment":
            return self.endowment_assurance(x, n, immediate_claims=immediate_claims)
        if kind == "pure_endowment":
            return self.pure_endowment(x, n)
        raise ValueError(f"unknown benefit type: {kind!r}")
