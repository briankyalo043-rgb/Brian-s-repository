"""Life tables.

A LifeTable holds q_x for a run of whole ages and builds l_x from a radix.
Fractional ages use the uniform distribution of deaths (UDD) assumption,
which is what the IFoA Formulae and Tables lean on most of the time.

am92() rebuilds the AM92 ultimate table straight from its published
Gompertz-Makeham graduation formula, so no copied table data is needed.
"""

from __future__ import annotations

import csv
import math
from functools import lru_cache
from typing import Callable, Dict, List, Mapping, Tuple

# AM92 graduation: mu_x = a0 + a1*t + exp(b0 + b1*t + b2*(2t^2 - 1)), t = (x - 70) / 50
AM92_PARAMS: Dict[str, float] = {
    "a0": 0.00005887,
    "a1": -0.0004988,
    "b0": -4.363378,
    "b1": 5.544956,
    "b2": -0.620345,
}


def am92_mu(x: float) -> float:
    """Force of mortality at exact age x under AM92 ultimate."""
    p = AM92_PARAMS
    t = (x - 70.0) / 50.0
    return p["a0"] + p["a1"] * t + math.exp(p["b0"] + p["b1"] * t + p["b2"] * (2.0 * t * t - 1.0))


def _simpson(f: Callable[[float], float], a: float, b: float, n: int = 100) -> float:
    if n % 2:
        n += 1
    h = (b - a) / n
    total = f(a) + f(b)
    for k in range(1, n):
        total += (4 if k % 2 else 2) * f(a + k * h)
    return total * h / 3.0


class LifeTable:
    """A single-decrement life table.

    Parameters
    ----------
    qx : mapping of age -> q_x
        Ages must be whole numbers with no gaps. Beyond the oldest age in
        the table everyone is assumed dead.
    radix : float
        l_x at the youngest age.
    name : str
        Just a label for printing.
    """

    def __init__(self, qx: Mapping[int, float], radix: float = 10_000.0, name: str = "custom"):
        if not qx:
            raise ValueError("qx can't be empty")
        ages = sorted(int(a) for a in qx)
        if ages != list(range(ages[0], ages[-1] + 1)):
            raise ValueError("ages in qx must be consecutive whole numbers")
        for age in ages:
            q = qx[age]
            if not 0.0 <= q <= 1.0:
                raise ValueError(f"q_{age} = {q} is not a probability")
        if radix <= 0:
            raise ValueError("radix must be positive")

        self.name = name
        self.radix = float(radix)
        self.min_age = ages[0]
        self.max_age = ages[-1]
        self._q: List[float] = [float(qx[a]) for a in ages]

        # l_x from min_age up to max_age + 1
        self._l: List[float] = [self.radix]
        for q in self._q:
            self._l.append(self._l[-1] * (1.0 - q))

    # ---------- constructors ----------

    @classmethod
    def from_mu(
        cls,
        mu: Callable[[float], float],
        min_age: int,
        max_age: int,
        radix: float = 10_000.0,
        name: str = "custom",
        close: bool = True,
    ) -> "LifeTable":
        """Build a table from a force of mortality, q_x = 1 - exp(-integral of mu over [x, x+1]).

        If close is True the last age gets q = 1 so the table runs out cleanly.
        """
        qx = {x: 1.0 - math.exp(-_simpson(mu, x, x + 1.0)) for x in range(min_age, max_age + 1)}
        if close:
            qx[max_age] = 1.0
        return cls(qx, radix=radix, name=name)

    @classmethod
    def from_csv(cls, path: str, radix: float = 10_000.0, name: str = "") -> "LifeTable":
        """Load a table from a CSV with columns 'age' and 'qx'."""
        qx: Dict[int, float] = {}
        with open(path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None or not {"age", "qx"} <= set(reader.fieldnames):
                raise ValueError("CSV needs 'age' and 'qx' columns")
            for row in reader:
                qx[int(row["age"])] = float(row["qx"])
        return cls(qx, radix=radix, name=name or path)

    # ---------- basic functions ----------

    def _check_age(self, x: float) -> None:
        if x < self.min_age:
            raise ValueError(f"age {x} is below the youngest age in the table ({self.min_age})")

    def q(self, x: int) -> float:
        """q_x for whole age x."""
        self._check_age(x)
        if x > self.max_age:
            return 1.0
        return self._q[int(x) - self.min_age]

    def p(self, x: int) -> float:
        """p_x = 1 - q_x."""
        return 1.0 - self.q(x)

    def l(self, x: float) -> float:
        """l_x. Fractional ages are interpolated linearly (UDD)."""
        self._check_age(x)
        top = self.max_age + 1
        if x >= top:
            return self._l[-1] if x == top else 0.0
        k = int(math.floor(x))
        f = x - k
        lk = self._l[k - self.min_age]
        if f == 0:
            return lk
        lk1 = self._l[k + 1 - self.min_age]
        return lk - f * (lk - lk1)

    def d(self, x: int) -> float:
        """d_x = l_x - l_{x+1}."""
        return self.l(x) - self.l(x + 1)

    def tpx(self, t: float, x: float) -> float:
        """Probability a life aged x survives t more years."""
        if t < 0:
            raise ValueError("t can't be negative")
        lx = self.l(x)
        if lx == 0:
            return 0.0
        return self.l(x + t) / lx

    def tqx(self, t: float, x: float) -> float:
        """Probability a life aged x dies within t years."""
        return 1.0 - self.tpx(t, x)

    def deferred_q(self, u: float, t: float, x: float) -> float:
        """u|t q_x: survive u years, then die in the following t years."""
        lx = self.l(x)
        if lx == 0:
            return 0.0
        return (self.l(x + u) - self.l(x + u + t)) / lx

    def curtate_expectation(self, x: int) -> float:
        """e_x, expected number of whole future years lived."""
        lx = self.l(x)
        if lx == 0:
            return 0.0
        return sum(self.l(x + k) for k in range(1, self.max_age + 2 - int(x))) / lx

    def complete_expectation(self, x: int) -> float:
        """e-circle_x. Under UDD this is exactly e_x + 1/2."""
        return self.curtate_expectation(x) + 0.5

    def ages(self) -> range:
        return range(self.min_age, self.max_age + 1)

    def rows(self, start: int | None = None, end: int | None = None) -> List[Tuple[int, float, float, float]]:
        """(age, q_x, l_x, d_x) tuples, handy for printing."""
        start = self.min_age if start is None else start
        end = self.max_age if end is None else end
        return [(x, self.q(x), self.l(x), self.d(x)) for x in range(start, end + 1)]

    def __repr__(self) -> str:
        return f"LifeTable(name={self.name!r}, ages={self.min_age}-{self.max_age}, radix={self.radix:g})"


@lru_cache(maxsize=1)
def am92() -> LifeTable:
    """AM92 ultimate (UK assured male lives), ages 17 to 120, radix 10,000.

    Rebuilt from the graduation formula. q_x agrees with the printed
    Formulae and Tables to 6 decimal places at the ages checked in the
    tests, and annuity values agree to the 3 decimals the tables show.
    l_x can differ from the printed column in the last couple of decimals
    because the printed one was built from rounded q_x.
    """
    return LifeTable.from_mu(am92_mu, 17, 120, radix=10_000.0, name="AM92 ultimate", close=True)
