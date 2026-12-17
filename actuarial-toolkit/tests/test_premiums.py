import pytest

from actkit import Expenses, LifeBasis, am92, gross_premium, net_premium, net_premium_reserve


@pytest.fixture(scope="module")
def b():
    return LifeBasis(am92(), 0.04)


def test_net_premium_equivalence(b):
    S, x, n = 100_000, 35, 25
    P = net_premium(b, x, benefit="endowment", n=n, sum_assured=S)
    assert P * b.annuity_due(x, n) == pytest.approx(S * b.endowment_assurance(x, n))


def test_gross_equals_net_without_expenses(b):
    kw = dict(benefit="term", n=20, sum_assured=50_000)
    assert gross_premium(b, 40, **kw) == pytest.approx(net_premium(b, 40, **kw))


def test_gross_premium_equation_balances(b):
    S, x, n = 200_000, 40, 20
    e = Expenses(initial=500, initial_pct=0.4, renewal=50, renewal_pct=0.03, claim=200)
    G = gross_premium(b, x, benefit="endowment", n=n, sum_assured=S, expenses=e)
    ann = b.annuity_due(x, n)
    A = b.endowment_assurance(x, n)
    lhs = G * ann
    rhs = (S + e.claim) * A + e.initial + e.initial_pct * G + (e.renewal + e.renewal_pct * G) * (ann - 1)
    assert lhs == pytest.approx(rhs)


def test_reserve_boundaries(b):
    kw = dict(benefit="endowment", n=20, sum_assured=10_000)
    assert net_premium_reserve(b, 40, 0, **kw) == pytest.approx(0.0, abs=1e-8)
    assert net_premium_reserve(b, 40, 20, **kw) == 10_000
    assert net_premium_reserve(b, 40, 20, benefit="term", n=20, sum_assured=10_000) == 0.0


def test_reserve_recursion(b):
    """(tV + P)(1 + i) = q * S + p * (t+1)V, year by year."""
    S, x, n = 10_000, 40, 20
    kw = dict(benefit="endowment", n=n, sum_assured=S)
    P = net_premium(b, x, **kw)
    tbl = b.table
    for t in range(n):
        V_t = net_premium_reserve(b, x, t, **kw)
        V_next = net_premium_reserve(b, x, t + 1, **kw)
        q = tbl.q(x + t)
        assert (V_t + P) * 1.04 == pytest.approx(q * S + (1 - q) * V_next, rel=1e-9)


def test_limited_premium_whole_life(b):
    P = net_premium(b, 30, benefit="whole_life", sum_assured=1, premium_term=35)
    assert P * b.annuity_due(30, 35) == pytest.approx(b.whole_life(30))
    # no premiums left after 35 years, so the reserve is just the benefit value
    assert net_premium_reserve(b, 30, 40, benefit="whole_life", premium_term=35) == pytest.approx(b.whole_life(70))


def test_silly_expenses_raise(b):
    with pytest.raises(ValueError):
        gross_premium(b, 40, benefit="term", n=5, expenses=Expenses(initial_pct=10.0))
