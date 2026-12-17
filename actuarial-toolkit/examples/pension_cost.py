"""How much would it cost today to buy a monthly pension at retirement?

Say someone wants KES 50,000 a month from age 60 for life, and they're 30 now.
We value it at 4% on AM92. AM92 is a UK table, so treat the answer as a
worked example of the maths, not a quote. For real Kenyan numbers you'd load
a local table with LifeTable.from_csv().

Run it:  python examples/pension_cost.py
"""

from actkit import LifeBasis, am92

basis = LifeBasis(am92(), 0.04)

monthly = 50_000
yearly = monthly * 12
age_now, retire_at = 30, 60

# value at 60 of 600,000 a year paid monthly in advance
a60_monthly = basis.annuity_due(retire_at, m=12)
cost_at_60 = yearly * a60_monthly

# value today of the same thing, deferred 30 years (only paid if they survive)
deferred = basis.annuity_due(age_now, m=12, deferred=retire_at - age_now)
cost_today = yearly * deferred

# level yearly saving from 30 to 60 that pays for it (premiums stop at death)
saving_years = retire_at - age_now
level_saving = cost_today / basis.annuity_due(age_now, saving_years)

print(f"ä60^(12) at 4%:                     {a60_monthly:.4f}")
print(f"Lump sum needed at 60:              KES {cost_at_60:,.0f}")
print(f"Value today at 30 (30-yr deferred): KES {cost_today:,.0f}")
print(f"Level yearly saving from 30 to 60:  KES {level_saving:,.0f}")
print(f"That's about KES {level_saving / 12:,.0f} a month.")
