import pytest

from actkit import LifeTable, am92


@pytest.fixture(scope="module")
def tbl():
    return am92()


@pytest.mark.parametrize(
    "age, q",
    [(40, 0.000937), (60, 0.008022), (70, 0.024783)],
)
def test_am92_qx_matches_printed_tables(tbl, age, q):
    assert round(tbl.q(age), 6) == q


def test_am92_shape(tbl):
    assert tbl.min_age == 17 and tbl.max_age == 120
    assert tbl.l(17) == 10_000
    assert tbl.q(120) == 1.0
    assert tbl.l(121) == 0.0
    assert tbl.l(130) == 0.0
    # mortality rises with age from the 30s onwards
    qs = [tbl.q(x) for x in range(30, 110)]
    assert all(b > a for a, b in zip(qs, qs[1:]))


def test_survival_multiplies(tbl):
    assert tbl.tpx(10, 40) == pytest.approx(tbl.tpx(5, 40) * tbl.tpx(5, 45))
    assert tbl.tpx(0, 50) == 1.0
    assert tbl.tqx(1, 50) == pytest.approx(tbl.q(50))


def test_udd_interpolation(tbl):
    assert tbl.l(40.5) == pytest.approx((tbl.l(40) + tbl.l(41)) / 2)
    assert tbl.tqx(0.25, 60) == pytest.approx(0.25 * tbl.q(60))


def test_deferred_q_sums_to_one(tbl):
    total = sum(tbl.deferred_q(k, 1, 50) for k in range(0, 121 - 50 + 1))
    assert total == pytest.approx(1.0)


def test_expectations(tbl):
    e = tbl.curtate_expectation(60)
    assert tbl.complete_expectation(60) == pytest.approx(e + 0.5)
    assert tbl.curtate_expectation(60) > tbl.curtate_expectation(70)


def test_from_csv_round_trip(tmp_path):
    path = tmp_path / "toy.csv"
    path.write_text("age,qx\n0,0.1\n1,0.2\n2,1.0\n", encoding="utf-8")
    t = LifeTable.from_csv(str(path), radix=1000)
    assert t.l(0) == 1000
    assert t.l(1) == pytest.approx(900)
    assert t.l(2) == pytest.approx(720)
    assert t.l(3) == 0
    assert t.curtate_expectation(0) == pytest.approx((900 + 720) / 1000)


def test_bad_tables():
    with pytest.raises(ValueError):
        LifeTable({20: 0.01, 22: 0.02})
    with pytest.raises(ValueError):
        LifeTable({20: 1.5})
    with pytest.raises(ValueError):
        am92().q(10)
