"""python -m krakenbot.evolve {run|status|list|rollback ID|baseline|verify|restart}"""

from __future__ import annotations

import argparse
import json
import sys

from . import runner
from .effects import declare
from .genome import baseline_genome
from .seal import SealStore


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="krakenbot.evolve")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--no-fetch", action="store_true")
    r.add_argument("--restart", action="store_true", help="paper-restart the bot via botctl if promoted")
    r.add_argument("--budget-min", type=float, default=15)
    r.add_argument("--pop", type=int, default=32)
    r.add_argument("--gens", type=int, default=20)
    r.add_argument("--seed", type=int)
    r.add_argument("--mem-mb", type=int, default=450)
    r.add_argument("--lookback-days", type=float, default=14,
                   help="OHLC window for this run (default 14, the long self-dev replay span)")
    r.add_argument("--no-resume", action="store_true", help="ignore the saved population checkpoint")
    r.add_argument("--no-llm", action="store_true", help="skip the LLM advisor this run")
    sub.add_parser("status")
    sub.add_parser("list")
    sub.add_parser("verify")
    rb = sub.add_parser("rollback")
    rb.add_argument("target", help="champion id, or 'baseline'")
    rb.add_argument("--restart", action="store_true")
    sub.add_parser("restart")
    sub.add_parser("sync", help="paper-restart only if the sealed champion differs from the one the bot runs")
    a = p.parse_args(argv)

    store = SealStore(runner.EVOLVE_DIR)
    hard, strat = runner.read_bot_settings()
    fee = hard["taker_fee"]
    if a.cmd == "run":
        runner.cap_memory(a.mem_mb)
        s = runner.run(fetch=not a.no_fetch, restart=a.restart, budget_s=a.budget_min * 60,
                       pop=a.pop, gens=a.gens, seed=a.seed,
                       lookback_days=a.lookback_days, resume=not a.no_resume,
                       llm=not a.no_llm)
        print(json.dumps({"promoted": s["promoted"], "restart": s["restart"], "elapsed_s": s["elapsed_s"],
                          "evaluated": s.get("evaluated"), "generations": s.get("generations"),
                          "early_stop": s.get("early_stop"), "resumed": s.get("resumed")}))
        return 0
    if a.cmd == "status":
        rec, why = store.load_verified(fee)
        print(json.dumps({"champion": rec["id"] if rec else None, "reason": why,
                          "chain": store.verify_chain(), "bots": runner.bot_processes()}, indent=1))
        return 0
    if a.cmd == "list":
        for rec in store.lineage():
            print(rec["id"], rec["kind"], "parent=" + str(rec.get("parent")), rec["seal"][:12])
        return 0
    if a.cmd == "verify":
        ok, why = store.verify_chain()
        print(why)
        return 0 if ok else 1
    if a.cmd == "rollback":
        with declare("fs.evolve", "bot.restart.paper"):
            rec = store.rollback(a.target, fee, baseline_genome(strat))
            print("current champion:", rec["id"], rec["kind"])
            if a.restart:
                print(runner.restart_paper_bot())
        return 0
    if a.cmd == "sync":
        rec, why = store.load_verified(fee)
        want = rec["id"] if rec else "builtin"
        active = runner.active_strategy()
        if active == want:
            print("in sync:", want)
            return 0
        with declare("bot.restart.paper"):
            print("champion", want, "!= running", active, "->", runner.restart_paper_bot())
        return 0
    if a.cmd == "restart":
        with declare("bot.restart.paper"):
            print(runner.restart_paper_bot())
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
