"""Command line front end.

    actkit table --from 40 --to 50
    actkit annuity --age 60 --rate 0.04 --monthly --amount 600000
    actkit premium --age 35 --term 25 --sum-assured 1000000 --rate 0.04 --benefit endowment
    actkit profit-test examples/unit_linked.json
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from .life import LifeBasis
from .mortality import LifeTable, am92
from .premiums import Expenses, gross_premium, net_premium
from .profit_test import ProfitTestBasis, UnitLinkedPolicy, profit_test


def _load_table(name: str) -> LifeTable:
    if name.upper() == "AM92":
        return am92()
    return LifeTable.from_csv(name)


def _cmd_table(args: argparse.Namespace) -> int:
    tbl = _load_table(args.table)
    start = args.start if args.start is not None else tbl.min_age
    end = args.end if args.end is not None else min(start + 20, tbl.max_age)
    print(f"{tbl.name}")
    print(f"{'age':>4}{'q_x':>12}{'l_x':>14}{'d_x':>12}{'e_x':>10}")
    for x, q, lx, dx in tbl.rows(start, end):
        print(f"{x:>4}{q:>12.6f}{lx:>14.4f}{dx:>12.4f}{tbl.curtate_expectation(x):>10.3f}")
    return 0


def _cmd_annuity(args: argparse.Namespace) -> int:
    basis = LifeBasis(_load_table(args.table), args.rate)
    m = 12 if args.monthly else args.m
    due = basis.annuity_due(args.age, args.term, m=m, deferred=args.deferred)
    arrear = basis.annuity_immediate(args.age, args.term, m=m, deferred=args.deferred)
    label = f"age {args.age}, i = {args.rate:.2%}"
    if args.term:
        label += f", term {args.term}"
    if args.deferred:
        label += f", deferred {args.deferred}"
    if m > 1:
        label += f", paid {m} times a year"
    print(label)
    print(f"  in advance (annuity due): {due:.5f}")
    print(f"  in arrear:                {arrear:.5f}")
    if args.amount:
        print(f"  cost of {args.amount:,.0f} a year in advance: {args.amount * due:,.2f}")
        print(f"  cost of {args.amount:,.0f} a year in arrear:  {args.amount * arrear:,.2f}")
    return 0


def _cmd_premium(args: argparse.Namespace) -> int:
    basis = LifeBasis(_load_table(args.table), args.rate)
    kw = dict(benefit=args.benefit, n=args.term, sum_assured=args.sum_assured)
    net = net_premium(basis, args.age, **kw)
    exp = Expenses(
        initial=args.initial_expense,
        initial_pct=args.initial_pct,
        renewal=args.renewal_expense,
        renewal_pct=args.renewal_pct,
        claim=args.claim_expense,
    )
    gross = gross_premium(basis, args.age, expenses=exp, **kw)
    term = "whole of life" if args.term is None else f"{args.term} years"
    print(f"{args.benefit} assurance, age {args.age}, {term}, sum assured {args.sum_assured:,.0f}, i = {args.rate:.2%}")
    print(f"  net annual premium:   {net:,.2f}")
    print(f"  gross annual premium: {gross:,.2f}")
    return 0


def _cmd_profit_test(args: argparse.Namespace) -> int:
    with open(args.config, encoding="utf-8") as fh:
        cfg = json.load(fh)
    pol = UnitLinkedPolicy(**cfg["policy"])
    basis_cfg = dict(cfg["basis"])
    mort = basis_cfg.get("mortality", 0.0)
    if isinstance(mort, str):
        basis_cfg["mortality"] = _load_table(mort)
    basis = ProfitTestBasis(**basis_cfg)
    zeroise = args.zeroise if args.zeroise is not None else bool(cfg.get("zeroise", False))
    result = profit_test(pol, basis, zeroise=zeroise)
    print(result.to_text())
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="actkit", description="Actuarial maths from the command line.")
    ap.add_argument("--version", action="version", version=f"actkit {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)

    t = sub.add_parser("table", help="print a life table")
    t.add_argument("--table", default="AM92", help="AM92 or a path to a CSV with age,qx columns")
    t.add_argument("--from", dest="start", type=int)
    t.add_argument("--to", dest="end", type=int)
    t.set_defaults(func=_cmd_table)

    a = sub.add_parser("annuity", help="value a life annuity")
    a.add_argument("--age", type=int, required=True)
    a.add_argument("--rate", type=float, default=0.04)
    a.add_argument("--term", type=int, default=None, help="leave out for whole of life")
    a.add_argument("--deferred", type=int, default=0)
    a.add_argument("--m", type=int, default=1, help="payments per year")
    a.add_argument("--monthly", action="store_true", help="shortcut for --m 12")
    a.add_argument("--amount", type=float, default=0.0, help="yearly amount, to get a cost")
    a.add_argument("--table", default="AM92")
    a.set_defaults(func=_cmd_annuity)

    p = sub.add_parser("premium", help="net and gross level premiums")
    p.add_argument("--age", type=int, required=True)
    p.add_argument("--term", type=int, default=None)
    p.add_argument("--benefit", choices=["whole_life", "term", "endowment", "pure_endowment"], default="endowment")
    p.add_argument("--sum-assured", type=float, default=1.0)
    p.add_argument("--rate", type=float, default=0.04)
    p.add_argument("--initial-expense", type=float, default=0.0)
    p.add_argument("--initial-pct", type=float, default=0.0)
    p.add_argument("--renewal-expense", type=float, default=0.0)
    p.add_argument("--renewal-pct", type=float, default=0.0)
    p.add_argument("--claim-expense", type=float, default=0.0)
    p.add_argument("--table", default="AM92")
    p.set_defaults(func=_cmd_premium)

    u = sub.add_parser("profit-test", help="unit-linked profit test from a JSON config")
    u.add_argument("config")
    z = u.add_mutually_exclusive_group()
    z.add_argument("--zeroise", dest="zeroise", action="store_true", default=None)
    z.add_argument("--no-zeroise", dest="zeroise", action="store_false")
    u.set_defaults(func=_cmd_profit_test)
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"actkit: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
