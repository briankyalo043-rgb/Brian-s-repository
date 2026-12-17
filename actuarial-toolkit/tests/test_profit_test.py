import pytest

from actkit import ProfitTestBasis, UnitLinkedPolicy, am92, profit_test


def simple_case(**basis_kw):
    pol = UnitLinkedPolicy(
        term=2,
        premium=1000,
        allocation=0.9,
        bid_offer_spread=0.05,
        management_charge=0.01,
        death_benefit_multiple=1.1,
        surrender_penalty=0.1,
    )
    kw = dict(
        unit_growth=0.06,
        non_unit_interest=0.04,
        risk_discount_rate=0.10,
        mortality=0.01,
        lapse=0.1,
        initial_expense=200,
    )
    kw.update(basis_kw)
    return pol, ProfitTestBasis(**kw)


def test_year_one_by_hand():
    pol, basis = simple_case()
    r = profit_test(pol, basis).rows[0]
    # unit fund
    assert r.allocated == pytest.approx(855.0)  # 1000 * 0.9 * 0.95
    assert r.management_charge == pytest.approx(9.063)  # 855 * 1.06 * 1%
    assert r.fund_end == pytest.approx(897.237)
    # non-unit fund
    assert r.unallocated_premium == pytest.approx(145.0)
    assert r.interest == pytest.approx(-2.2)  # (145 - 200) * 4%
    assert r.death_cost == pytest.approx(0.01 * 0.1 * 897.237)
    assert r.surrender_profit == pytest.approx(0.99 * 0.1 * 0.1 * 897.237)
    expected = -55 - 2.2 + 9.063 - 0.01 * 0.1 * 897.237 + 0.99 * 0.1 * 0.1 * 897.237
    assert r.profit == pytest.approx(expected)


def test_no_lapses_in_final_year():
    pol, basis = simple_case()
    rows = profit_test(pol, basis).rows
    assert rows[-1].w == 0.0
    assert rows[-1].surrender_profit == 0.0


def test_in_force_and_signature():
    pol, basis = simple_case()
    res = profit_test(pol, basis)
    assert res.rows[1].in_force == pytest.approx(0.99 * 0.9)
    for row in res.rows:
        assert row.signature == pytest.approx(row.in_force * row.profit_after_reserves)
    npv = sum(s * 1.1 ** -(t + 1) for t, s in enumerate(res.profit_signature))
    assert res.npv == pytest.approx(npv)
    epv = 1000 * (1 + 0.99 * 0.9 / 1.1)
    assert res.epv_premiums == pytest.approx(epv)
    assert res.profit_margin == pytest.approx(npv / epv)


def test_no_decrements_means_signature_equals_vector():
    pol, basis = simple_case(mortality=0.0, lapse=0.0)
    res = profit_test(pol, basis)
    assert res.profit_signature == pytest.approx(res.profit_vector)


def loyalty_case(**kw):
    pol = UnitLinkedPolicy(
        term=10,
        premium=1200,
        allocation=[0.7, 1.02, 1.02, 1.02, 1.02, 1.12, 1.02],
        bid_offer_spread=0.05,
        management_charge=0.012,
        death_benefit_multiple=1.1,
        surrender_penalty=[0.25, 0.2, 0.15, 0.1, 0.05, 0.0],
    )
    base = dict(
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
    base.update(kw)
    return pol, ProfitTestBasis(**base)


def test_zeroising_removes_later_losses():
    pol, basis = loyalty_case()
    raw = profit_test(pol, basis)
    zer = profit_test(pol, basis, zeroise=True)
    assert any(p < 0 for p in raw.profit_vector[1:])  # the example really has a later loss
    assert all(p >= -1e-9 for p in zer.profit_vector[1:])
    assert zer.rows[0].reserve_start == 0.0
    assert zer.rows[-1].reserve_end == 0.0
    # reserves earn 4% but profits are discounted at 10%, so NPV has to fall
    assert zer.npv < raw.npv


def test_zeroising_at_the_risk_discount_rate_leaves_npv_alone():
    pol, basis = loyalty_case(reserve_interest=0.10)
    raw = profit_test(pol, basis)
    zer = profit_test(pol, basis, zeroise=True)
    assert zer.npv == pytest.approx(raw.npv)


def test_irr_makes_npv_zero():
    pol, basis = loyalty_case()
    res = profit_test(pol, basis, zeroise=True)
    assert res.irr is not None
    pv = sum(s * (1 + res.irr) ** -(t + 1) for t, s in enumerate(res.profit_signature))
    assert pv == pytest.approx(0.0, abs=1e-6)


def test_allocation_list_repeats_last_value():
    pol = UnitLinkedPolicy(term=4, premium=100, allocation=[0.5, 1.0], bid_offer_spread=0.0, management_charge=0.0)
    basis = ProfitTestBasis(unit_growth=0.0, non_unit_interest=0.0, risk_discount_rate=0.0)
    allocated = [r.allocated for r in profit_test(pol, basis).rows]
    assert allocated == [50, 100, 100, 100]


def test_minimum_death_benefit():
    pol = UnitLinkedPolicy(term=1, premium=100, minimum_death_benefit=10_000, bid_offer_spread=0, management_charge=0)
    basis = ProfitTestBasis(unit_growth=0.0, non_unit_interest=0.0, risk_discount_rate=0.0, mortality=0.001)
    row = profit_test(pol, basis).rows[0]
    assert row.death_cost == pytest.approx(0.001 * (10_000 - 100))


def test_table_needs_entry_age():
    pol = UnitLinkedPolicy(term=3, premium=100)
    basis = ProfitTestBasis(unit_growth=0.05, non_unit_interest=0.03, risk_discount_rate=0.08, mortality=am92())
    with pytest.raises(ValueError):
        profit_test(pol, basis)


def test_text_report_runs():
    pol, basis = loyalty_case()
    text = profit_test(pol, basis, zeroise=True).to_text()
    assert "PROFIT VECTOR AND SIGNATURE (after zeroising)" in text
    assert "NPV at 10.00%" in text
