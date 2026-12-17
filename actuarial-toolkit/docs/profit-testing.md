# How the unit-linked profit test works

These are my notes on what `actkit.profit_test` actually does, step by step. They follow the CM1 approach.

## The idea

A unit-linked policy splits money into two pots.

The **unit fund** belongs to the policyholder. Premiums buy units, the units grow with the investment returns, and the company takes charges out. Whatever is left in the fund is what gets paid out on death, surrender or maturity.

The **non-unit fund** is the company's side. It gets the bits of premium that weren't allocated to units, the bid/offer spread, the management charges and any surrender penalties. It pays expenses and any death benefit above the unit fund value. The profit test is really just a projection of this second pot.

## Step 1: the unit fund

Everything is per policy in force at the start of year $t$. With premium $P$, allocation rate $\alpha_t$ and bid/offer spread $s$:

$$\text{allocated}_t = P\,\alpha_t\,(1 - s)$$

The fund grows at rate $g$ and then the annual management charge $m$ comes off at the end of the year:

$$F_t = \left(F_{t-1} + \text{allocated}_t - \text{fee}\right)(1+g)(1-m)$$

$$\text{AMC}_t = m\left(F_{t-1} + \text{allocated}_t - \text{fee}\right)(1+g)$$

## Step 2: the non-unit cash flows

Again per policy in force at the start of year $t$:

| Item | Formula |
|---|---|
| Unallocated premium | $P - \text{allocated}_t$ |
| Expenses | $E_t$ |
| Interest | $i_{nu}\,(P - \text{allocated}_t + \text{fee} - E_t)$ |
| Management charge | $\text{AMC}_t$ |
| Extra death cost | $q_{x+t-1}\,(DB_t - F_t)$ |
| Surrender profit | $(1 - q_{x+t-1})\,w_t\,\pi_t\,F_t$ |

where $DB_t = \max(k F_t,\ S_{min})$ and $\pi_t$ is the surrender penalty as a proportion of the fund.

Add them up (with expenses and death cost as negatives) and you get the profit vector entry $PRO_t$.

## Step 3: zeroising

A negative $PRO_t$ after year 1 means the company would have to put money in later. Prudent practice is to hold a reserve now so that never happens. Working backwards from the end with ${}_nV = 0$:

$${}_{t-1}V = \max\left(0,\ \frac{p_t\,{}_tV - PRO_t}{1 + i_r}\right)$$

where $p_t = (1-q)(1-w)$ is the chance of still being in force at the end of year $t$. Then the revised profit is

$$PRO'_t = PRO_t + (1+i_r)\,{}_{t-1}V - p_t\,{}_tV$$

For any year where a reserve was needed, $PRO'_t$ comes out at exactly zero. The cost just moves to earlier years.

## Step 4: signature and NPV

The profit signature weights each year by the chance the policy is still around at the start of it:

$$\sigma_t = {}_{t-1}p \cdot PRO'_t, \qquad {}_{t-1}p = \prod_{s=1}^{t-1}(1-q_s)(1-w_s)$$

Then at risk discount rate $r$:

$$\text{NPV} = \sum_{t=1}^{n} \sigma_t\,(1+r)^{-t}$$

$$\text{profit margin} = \frac{\text{NPV}}{\sum_{t=1}^{n} {}_{t-1}p\,P\,(1+r)^{-(t-1)}}$$

The IRR is the $r$ that makes the NPV zero, and the discounted payback period is the first year after which the running NPV stays at or above zero.

## Why zeroising lowers the NPV

The reserve earns $i_r$, but the shareholder discounts at $r$. If $r > i_r$, locking money away costs something. If $r = i_r$ exactly, zeroising just moves money around in time with no cost, and the NPV is unchanged. `tests/test_profit_test.py` checks both of these.
