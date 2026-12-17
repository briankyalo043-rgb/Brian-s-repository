from pathlib import Path

from actkit.cli import main

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "unit_linked.json"


def test_table(capsys):
    assert main(["table", "--from", "40", "--to", "42"]) == 0
    out = capsys.readouterr().out
    assert "AM92" in out and "0.000937" in out


def test_annuity(capsys):
    assert main(["annuity", "--age", "60", "--rate", "0.04"]) == 0
    assert "14.13" in capsys.readouterr().out


def test_premium(capsys):
    assert main(["premium", "--age", "35", "--term", "25", "--sum-assured", "1000000"]) == 0
    assert "net annual premium" in capsys.readouterr().out


def test_profit_test(capsys):
    assert main(["profit-test", str(EXAMPLE)]) == 0
    out = capsys.readouterr().out
    assert "after zeroising" in out
    assert main(["profit-test", str(EXAMPLE), "--no-zeroise"]) == 0
    assert "after zeroising" not in capsys.readouterr().out


def test_errors_return_nonzero(capsys):
    assert main(["annuity", "--age", "5"]) == 2
    assert "below the youngest age" in capsys.readouterr().err
