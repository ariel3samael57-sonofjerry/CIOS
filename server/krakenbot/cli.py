import argparse, os
from pathlib import Path
from .config import load
from .api import Kraken
from .journal import Journal

def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["preflight", "status", "start-live", "start-paper", "start-stocks", "stop", "journal"])
    a = p.parse_args()
    c = load()
    if a.cmd == "status":
        print(
            "version=" + __import__("krakenbot").__version__ + " live="
            + str(c.live)
            + " execute_orders="
            + str(getattr(c, "execute_orders", False))
        )
        return
    if a.cmd == "preflight":
        if not c.key or not c.secret:
            raise SystemExit("MISSING_KRAKEN_CREDENTIALS")
        Kraken(c).private("Balance")
        print("KRAKEN_API_READY")
        return
    if a.cmd == "journal":
        print(Journal().tail_text())
        return
    if a.cmd == "stop":
        os.system("pkill -f 'python.*krakenbot.cli start-(live|paper)' || true")
        return
    if a.cmd == "start-paper":
        # Paper mode: force both flags off regardless of .env, and block any
        # non-read-only private call (AddOrder etc.) at the API layer.
        from .paper import PaperGuard
        from .worker import run
        c.live = False
        c.execute_orders = False
        run(PaperGuard(Kraken(c)), c)
        return
    if a.cmd == "start-stocks":
        # Stock arm: paper-only by construction. Same forced flags and
        # PaperGuard wrap as start-paper; the stock worker only ever
        # calls public endpoints.
        from .paper import PaperGuard
        from .stock_worker import run_stocks
        c.live = False
        c.execute_orders = False
        run_stocks(PaperGuard(Kraken(c)), c)
        return
    if a.cmd == "start-live":
        if not c.live:
            raise SystemExit("LIVE_TRADING=false; refusing live start")
        from .worker import run
        run(Kraken(c), c)

if __name__ == "__main__":
    main()
