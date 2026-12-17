"""A 10-year unit-linked contract, profit tested with and without zeroising.

This mirrors the structure of a CM1 exam question: unit fund first, then the
non-unit cash flows, then the profit signature and NPV. The year 6 loyalty
allocation of 112% makes year 6 lose money, so zeroising has something to do.

Run it:  python examples/profit_test_walkthrough.py
"""

from actkit import ProfitTestBasis, UnitLinkedPolicy, am92, profit_test

policy = UnitLinkedPolicy(
    term=10,
    premium=1200,
    allocation=[0.70, 1.02, 1.02, 1.02, 1.02, 1.12, 1.02],
    bid_offer_spread=0.05,
    management_charge=0.012,
    death_benefit_multiple=1.1,  # 110% of the bid value of units
    surrender_penalty=[0.25, 0.20, 0.15, 0.10, 0.05, 0.0],
)

basis = ProfitTestBasis(
    unit_growth=0.07,
    non_unit_interest=0.04,
    risk_discount_rate=0.10,
    mortality=am92(),
    entry_age=40,
    lapse=[0.12, 0.08, 0.06, 0.05, 0.04],
    initial_expense=350,
    initial_expense_pct=0.15,
    renewal_expense=60,
    renewal_expense_pct=0.01,
    expense_inflation=0.04,
)

raw = profit_test(policy, basis)
zeroised = profit_test(policy, basis, zeroise=True)

print(zeroised.to_text())
print()
print("Effect of zeroising")
print(f"  NPV before: {raw.npv:,.2f}   after: {zeroised.npv:,.2f}")
print(f"  margin before: {raw.profit_margin:.3%}   after: {zeroised.profit_margin:.3%}")
print("  NPV drops because money sits in reserves earning 4% while profits are discounted at 10%.")
