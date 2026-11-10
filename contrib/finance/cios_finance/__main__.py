"""financectl: ``python -m cios_finance <command>``.

Replaces Kraken Alpha's click-based ``botctl`` with argparse (no extra
dependency). Every command is offline and paper-only unless noted.
"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .config import env_flag, live_enabled, load_config
from .connectors.synthetic import SyntheticMarket
from .integration.adapter import AlphaLiveAdapter
from .journal import SOURCE, FinanceJournal
from .strategies.arbitrage import find_gap
from .strategies.registry import build_default_registry


def cmd_status(cfg, args) -> int:
    print(json.dumps({"version": __version__, "mode": cfg["mode"], "live_enabled": live_enabled(cfg),
                      "journal_impl": SOURCE, "registry": build_default_registry(cfg).summary()}, indent=2))
    return 0


def cmd_preflight(cfg, args) -> int:
    ok = True
    checks = [
        ("config mode", cfg["mode"] in ("paper", "live")),
        ("experimental alphas kept out of live", not cfg["ensemble"].get("allow_experimental_in_live")),
        ("registry loads", build_default_registry(cfg).summary()["total"] > 0),
    ]
    if cfg["mode"] == "live":
        checks += [("live_trading true in config", bool(cfg.get("live_trading"))),
                   ("FINANCE_LIVE_TRADING=true in env", env_flag("FINANCE_LIVE_TRADING"))]
    for name, passed in checks:
        ok &= passed
        print(("PASS " if passed else "FAIL ") + name)
    print("LIVE" if live_enabled(cfg) else "PAPER (default): no venue orders will be sent")
    return 0 if ok else 1


def cmd_paper(cfg, args) -> int:
    journal = FinanceJournal(args.journal)
    adapter = AlphaLiveAdapter(cfg, journal=journal, dry_run=True)
    market = SyntheticMarket(seed=args.seed)
    for pair in cfg["pairs"]:
        ohlc = {tf: market.fetch_ohlcv(pair, tf, 200) for tf in ("1m", "5m", "15m")}
        adapter.paper.set_price(pair, float(ohlc["1m"]["close"].iloc[-1]))
        res = adapter.run_pair_cycle(pair, ohlc, {}, market.fetch_order_book(pair))
        print(f"{pair}: signals={res['signals_count']} opps={len(res['opportunities'])} "
              f"paper_intents={len(res['submitted_intents'])} rejected={len(res['rejected'])}")
    sys.stdout.write("".join(journal.lines))
    return 0


def cmd_arb(cfg, args) -> int:
    a = {"bid": args.bid_a, "ask": args.ask_a}
    b = {"bid": args.bid_b, "ask": args.ask_b}
    gap = find_gap(args.symbol, a, b, "A", "B", cfg["arbitrage"]["taker_fee"], cfg["arbitrage"]["min_spread"])
    print(json.dumps(gap.__dict__ if gap else None))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="financectl", description="CIOS financial arm")
    p.add_argument("--config", help="YAML/JSON config (default: built-in paper defaults)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("preflight")
    pp = sub.add_parser("paper", help="one offline paper cycle on synthetic data")
    pp.add_argument("--seed", type=int, default=7)
    pp.add_argument("--journal", default=None, help="append CIOS journal lines to this file")
    pa = sub.add_parser("arb", help="check a two-venue gap from quotes")
    pa.add_argument("symbol")
    for n in ("bid_a", "ask_a", "bid_b", "ask_b"):
        pa.add_argument(n, type=float)
    args = p.parse_args(argv)
    cfg = load_config(args.config)
    return {"status": cmd_status, "preflight": cmd_preflight, "paper": cmd_paper, "arb": cmd_arb}[args.cmd](cfg, args)


if __name__ == "__main__":
    raise SystemExit(main())
