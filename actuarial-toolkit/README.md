# actkit

[![tests](https://github.com/briankyalo043-rgb/Brian-s-repository/actions/workflows/actuarial-toolkit-tests.yml/badge.svg)](https://github.com/briankyalo043-rgb/Brian-s-repository/actions/workflows/actuarial-toolkit-tests.yml)
![python](https://img.shields.io/badge/python-3.9%2B-blue)
![dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

Actuarial maths in plain Python. Life tables, annuities, assurances, premiums, reserves and unit-linked profit testing.

I'm an actuarial science student at Multimedia University of Kenya, working through the IFoA exams. Doing profit tests by hand in a spreadsheet gets old fast, and it's easy to get a number without really knowing why it's right. So I wrote the maths out as code instead. Every function maps to something in the CM1 notation, and the tests check it against values from the Formulae and Tables.

No numpy, no pandas. Just the standard library, so you can read every line and see exactly what's happening.

## What's in it

| Module | What it does |
|---|---|
| `actkit.interest` | $v$, $d$, $\delta$, $i^{(p)}$, $d^{(p)}$, $a_{\overline{n}\rvert}$, $\ddot{a}_{\overline{n}\rvert}$, $s_{\overline{n}\rvert}$, $(Ia)_{\overline{n}\rvert}$, present values, IRR |
| `actkit.mortality` | `LifeTable` with $l_x$, $q_x$, ${}_tp_x$, ${}_{u\rvert t}q_x$, $e_x$, UDD for fractional ages, CSV loading. AM92 ultimate rebuilt from its graduation formula |
| `actkit.life` | $\ddot{a}_x$, $\ddot{a}_{x:\overline{n}\rvert}$, $a_x$, deferred annuities, monthly annuities (Woolhouse), $A_x$, $A^1_{x:\overline{n}\rvert}$, $A_{x:\overline{n}\rvert}$, ${}_nE_x$, immediate claims |
| `actkit.premiums` | Net and gross premiums by the equivalence principle, prospective net premium reserves |
| `actkit.profit_test` | Unit-linked profit testing: unit fund, non-unit cash flows, profit vector, profit signature, NPV, profit margin, IRR, discounted payback, zeroising with non-unit reserves |
| `actkit.cli` | All of the above from the terminal |

## Install

```bash
git clone https://github.com/briankyalo043-rgb/Brian-s-repository.git
cd Brian-s-repository/actuarial-toolkit
pip install -e ".[dev]"
pytest
```

## Quick tour

### Annuities and assurances

```python
from actkit import LifeBasis, am92

b = LifeBasis(am92(), 0.04)

b.annuity_due(60)              # ä60           = 14.134
b.annuity_due(40, 25)          # ä40:25
b.annuity_due(60, m=12)        # ä60^(12)      ≈ 13.675
b.annuity_due(30, deferred=30) # 30|ä30
b.whole_life(40)               # A40           = 0.23056
b.endowment_assurance(40, 20)  # A40:20
b.pure_endowment(40, 20)       # 20E40
```

The printed AM92 values come out exactly: ä40 = 20.005, ä60 = 14.134, ä70 = 10.375, A40 = 0.23056 at 4%.

### Premiums and reserves

```python
from actkit import Expenses, gross_premium, net_premium, net_premium_reserve

net = net_premium(b, 35, benefit="endowment", n=25, sum_assured=1_000_000)

gross = gross_premium(
    b, 35, benefit="endowment", n=25, sum_assured=1_000_000,
    expenses=Expenses(initial=5_000, initial_pct=0.5, renewal_pct=0.03, claim=1_000),
)

V10 = net_premium_reserve(b, 35, 10, benefit="endowment", n=25, sum_assured=1_000_000)
```

The tests check the reserves satisfy the recursion $({}_tV + P)(1+i) = q_{x+t}S + p_{x+t}\,{}_{t+1}V$ every year, so the numbers hang together.

### Unit-linked profit test

This is the part I built the whole thing around. You describe the product and the basis, and it gives you the full working you'd write out in an exam.

```python
from actkit import ProfitTestBasis, UnitLinkedPolicy, am92, profit_test

policy = UnitLinkedPolicy(
    term=10,
    premium=1200,
    allocation=[0.70, 1.02, 1.02, 1.02, 1.02, 1.12, 1.02],  # 112% loyalty allocation in year 6
    bid_offer_spread=0.05,
    management_charge=0.012,
    death_benefit_multiple=1.1,                              # 110% of bid value of units
    surrender_penalty=[0.25, 0.20, 0.15, 0.10, 0.05, 0.0],
)

basis = ProfitTestBasis(
    unit_growth=0.07,
    non_unit_interest=0.04,
    risk_discount_rate=0.10,
    mortality=am92(), entry_age=40,
    lapse=[0.12, 0.08, 0.06, 0.05, 0.04],
    initial_expense=350, initial_expense_pct=0.15,
    renewal_expense=60, renewal_expense_pct=0.01, expense_inflation=0.04,
)

result = profit_test(policy, basis, zeroise=True)
print(result.to_text())
```

Output (last block):

```
PROFIT VECTOR AND SIGNATURE (after zeroising)
 yr reserve b/f reserve c/f      profit    in force   signature
  1        0.00        0.00      -97.67    1.000000      -97.67
  2        0.00        0.00       20.76    0.879176       18.25
  3        0.00        0.00       31.71    0.808021       25.62
  4        0.00       21.40       19.09    0.758702       14.49
  5       21.40       68.06        0.00    0.719896        0.00
  6       68.06        0.00        0.00    0.690183        0.00
  7        0.00        0.00       64.91    0.661605       42.95
  8        0.00        0.00       83.00    0.634111       52.63
  9        0.00        0.00      102.09    0.607649       62.03
 10        0.00        0.00      122.21    0.582172       71.15

NPV at 10.00% risk discount rate: 55.77
EPV of premiums:   6,223.84
Profit margin:     0.8961%
IRR:               20.2412%
Discounted payback: year 8
```

You can see the year 6 loss getting zeroised. Reserves get built up at the end of years 4 and 5 to cover it, which cuts the profit in years 4 and 5 instead. And the NPV drops from 57.94 to 55.77, because that money is sitting in reserves earning 4% while profits are discounted at 10%. If you zeroise at the risk discount rate the NPV doesn't move at all, and there's a test for that too.

There's a longer explanation of the mechanics in [docs/profit-testing.md](docs/profit-testing.md).

### From the terminal

```bash
actkit table --from 40 --to 45
actkit annuity --age 60 --rate 0.04 --monthly --amount 600000
actkit premium --age 35 --term 25 --sum-assured 1000000 --benefit endowment --initial-expense 5000 --initial-pct 0.5
actkit profit-test examples/unit_linked.json
```

```
$ actkit annuity --age 60 --rate 0.04 --monthly --amount 600000
age 60, i = 4.00%, paid 12 times a year
  in advance (annuity due): 13.67528
  in arrear:                13.59194
  cost of 600,000 a year in advance: 8,205,165.64
  cost of 600,000 a year in arrear:  8,155,165.64
```

## About AM92 here

I didn't copy the AM92 table in. It's rebuilt from the published graduation formula

$$\mu_x = a_0 + a_1 t + \exp\left(b_0 + b_1 t + b_2(2t^2 - 1)\right), \qquad t = \frac{x - 70}{50}$$

with $q_x = 1 - \exp\left(-\int_x^{x+1}\mu_s\,ds\right)$ done by Simpson's rule. The $q_x$ values match the printed table to 6 decimals and the annuity values match to the 3 decimals the tables give. $l_x$ can be off in the second decimal place, because the printed column was built from rounded $q_x$. Only the ultimate table is here for now, not select.

AM92 is UK assured male lives, so it's for exam practice. If you want something closer to home, put any table in a CSV with `age,qx` columns and load it with `LifeTable.from_csv()`.

## Assumptions worth knowing

- Death benefits are paid at the end of the year of death unless you pass `immediate_claims=True`.
- Monthly annuities use the two-term Woolhouse approximation, same as the Core Reading.
- In the profit test, deaths happen through the year and withdrawals only at the end of the year among survivors. Nobody withdraws at the end of the final year, they mature.
- Expenses are paid at the start of the year. Year 1 gets the initial expense, years 2 onward get renewal expenses, and the fixed part inflates from outset.
- The management charge comes off the fund at the end of the year, after growth.
- Year 1 losses can't be zeroised (there's no earlier year to fund a reserve from), so the recursion only zeroises years 2 onwards.

## Project layout

```
actkit/
  interest.py      compound interest
  mortality.py     LifeTable, AM92
  life.py          annuities and assurances
  premiums.py      premiums and reserves
  profit_test.py   unit-linked profit testing
  cli.py           command line
examples/          runnable scripts and a JSON config
docs/              notes on the theory
tests/             52 tests, run on Python 3.9 to 3.13 in CI
```

## What's next

- AM92 select and the PMA92/PFA92 pension tables
- Joint life and last survivor annuities
- Conventional with-profits profit testing
- Multiple decrement tables
- A small Streamlit front end so non-coders can play with the profit test

## Author

Brian, actuarial science student at Multimedia University of Kenya, Nairobi. Studying for IFoA exams and building things with Python on the side.

If you spot a mistake in the maths, open an issue. I'd honestly rather know.

## License

MIT
