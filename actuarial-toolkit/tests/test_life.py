import pytest

from actkit import LifeBasis, am92


@pytest.fixture(scope="module")
def b():
    return LifeBasis(am92(), 0.04)


@pytest.mark.parametrize("age, value", [(40, 20.005), (60, 14.134), (70, 10.375)])
def test_annuity_due_matches_printed_tables(b, age, value):
    assert round(b.annuity_due(age), 3) == value


def test_whole_life_assurance_matches_printed_tables(b):
    assert round(b.whole_life(40), 5) == 0.23056


def test_premium_conversion_identity(b):
    for x in (30, 45, 60, 75):
        assert b.whole_life(x) == pytest.approx(1 - b.d * b.annuity_due(x), abs=1e-10)
        assert b.endowment_assurance(x, 20) == pytest.approx(1 - b.d * b.annuity_due(x, 20), abs=1e-10)


def test_arrear_vs_advance(b):
    assert b.annuity_immediate(60) == pytest.approx(b.annuity_due(60) - 1, abs=1e-10)
    n = 15
    assert b.annuity_immediate(50, n) == pytest.approx(b.annuity_due(50, n) - 1 + b.pure_endowment(50, n))


def test_deferred_split(b):
    x, n = 45, 20
    whole = b.annuity_due(x)
    assert whole == pytest.approx(b.annuity_due(x, n) + b.annuity_due(x, deferred=n))
    assert b.whole_life(x) == pytest.approx(b.term_assurance(x, n) + b.deferred_assurance(x, n))


def test_woolhouse_monthly(b):
    assert b.annuity_due(60, m=12) == pytest.approx(b.annuity_due(60) - 11 / 24, abs=1e-9)


def test_immediate_claims(b):
    assert b.term_assurance(40, 10, immediate_claims=True) == pytest.approx(1.04 ** 0.5 * b.term_assurance(40, 10))


def test_pure_endowment(b):
    tbl = am92()
    assert b.pure_endowment(40, 20) == pytest.approx(1.04 ** -20 * tbl.l(60) / tbl.l(40))


def test_benefit_dispatch(b):
    assert b.benefit("whole-life", 40) == b.whole_life(40)
    assert b.benefit("term", 40, 10) == b.term_assurance(40, 10)
    with pytest.raises(ValueError):
        b.benefit("term", 40)
    with pytest.raises(ValueError):
        b.benefit("annuity", 40, 10)
