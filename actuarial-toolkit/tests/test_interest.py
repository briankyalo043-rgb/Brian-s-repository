import math

import pytest

from actkit import interest as it


def test_basic_rates():
    assert it.v(0.05) == pytest.approx(1 / 1.05)
    assert it.d(0.05) == pytest.approx(0.05 / 1.05)
    assert it.delta(0.05) == pytest.approx(math.log(1.05))


def test_nominal_round_trip():
    for p in (2, 4, 12, 365):
        ip = it.nominal_interest(0.06, p)
        assert it.effective_from_nominal(ip, p) == pytest.approx(0.06)
    # i^(12) at 5%, Formulae and Tables gives i/i^(12) = 1.022715
    assert 0.05 / it.nominal_interest(0.05, 12) == pytest.approx(1.022715, abs=1e-6)


def test_annuity_certain_known_values():
    # a_10 and s_10 at 5% from compound interest tables
    assert it.annuity_certain(10, 0.05) == pytest.approx(7.7217, abs=1e-4)
    assert it.annuity_certain(10, 0.05, due=True) == pytest.approx(8.1078, abs=1e-4)
    assert it.accumulated_annuity_certain(10, 0.05) == pytest.approx(12.5779, abs=1e-4)


def test_pthly_annuity_matches_ratio():
    a = it.annuity_certain(10, 0.05)
    a12 = it.annuity_certain(10, 0.05, p=12)
    assert a12 == pytest.approx(a * 0.05 / it.nominal_interest(0.05, 12))


def test_increasing_annuity_against_brute_force():
    i, n = 0.05, 10
    brute = sum(k * (1 + i) ** -k for k in range(1, n + 1))
    assert it.increasing_annuity(n, i) == pytest.approx(brute)
    brute_due = sum(k * (1 + i) ** -(k - 1) for k in range(1, n + 1))
    assert it.increasing_annuity(n, i, due=True) == pytest.approx(brute_due)


def test_zero_interest():
    assert it.annuity_certain(7, 0.0) == 7
    assert it.increasing_annuity(4, 0.0) == 10


def test_present_value_and_irr():
    assert it.present_value([-100, 110], 0.10) == pytest.approx(0.0)
    assert it.irr([-100, 110]) == pytest.approx(0.10, abs=1e-8)
    assert it.irr([-1000, 300, 400, 500]) == pytest.approx(0.0889633947, abs=1e-6)
    assert it.irr([10, 20, 30]) is None


def test_bad_inputs():
    with pytest.raises(ValueError):
        it.v(-1.5)
    with pytest.raises(ValueError):
        it.annuity_certain(-1, 0.05)
    with pytest.raises(ValueError):
        it.present_value([1, 2], 0.05, times=[0])
