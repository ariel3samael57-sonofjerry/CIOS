"""Coverage tests for krakenbot config/cli/reconcile/nonce/worker/paper_worker.

No real credentials, no network, no live trading: the live path is
exercised once with a fake API and execute_orders=True on an in-memory
config; start-paper/start-live CLI paths are NOT run (they loop).
"""

import json
import os
import sys
import time
from pathlib import Path

import pytest

from krakenbot import cli as C
from krakenbot import config as CFG
from krakenbot import reconcile as RC
from krakenbot import worker as W
from krakenbot.config import Config
from krakenbot.journal import Journal
from krakenbot.nonce import Nonce
from krakenbot.paper import PaperGuard, PaperModeViolation


class FakeApi:
    def __init__(self, balance=None, ohlc_rows=None, ticker=None):
        self.balance = balance or {"ZUSD": "100000"}
        self.ohlc_rows = ohlc_rows or []
        self.ticker = ticker or {}
        self.private_calls = []
        self.public_calls = []

    def private(self, m, d=None):
        self.private_calls.append((m, d))
        if m == "Balance":
            return dict(self.balance)
        if m == "OpenOrders":
            return {"open": {"tx1": {"descr": {"pair": "XXBTZUSD"}}}}
        if m == "ClosedOrders":
            return {"closed": {"tx2": {}}}
        if m == "QueryOrders":
            return {d["txid"]: {"status": "closed"}}
        if m == "AddOrder":
            return {"txid": ["OID-1"]}
        return {}

    def public(self, m, d=None):
        self.public_calls.append((m, d))
        if m == "OHLC":
            return {"XXBTZUSD": self.ohlc_rows, "last": 1}
        if m == "Ticker":
            return dict(self.ticker)
        return {}


def _rows(n=60, base=100.0, step=300, t0=1_700_000_000):
    return [[t0 + i * step, repr(base), repr(base), repr(base), repr(base), "0", "10", 1]
            for i in range(n)]


def _cfg(**kw):
    base = dict(key="k", secret="c2VjcmV0", base_url="https://api.kraken.com",
                nonce_path="data/kraken_nonce", poll=30, min_conf=0.62,
                max_pos=0.20, risk=0.01, daily_loss=0.03, max_positions=3,
                sl=0.012, tp=0.024, trail=0.010, max_spread=0.003,
                live=False, execute_orders=False, taker_fee=0.0026, cooldown=300)
    base.update(kw)
    return Config(**base)


class TestConfig:
    def test_load_from_env_file(self, tmp_path, monkeypatch):
        env = tmp_path / ".env"
        env.write_text("KRAKEN_API_KEY=abc\nKRAKEN_API_SECRET=xyz\nLIVE_TRADING=true\n"
                       "EXECUTE_ORDERS=true\nPOLL_SECONDS=7\nMIN_CONFIDENCE=0.7\n")
        for k in ("KRAKEN_API_KEY", "KRAKEN_API_SECRET", "LIVE_TRADING",
                  "EXECUTE_ORDERS", "POLL_SECONDS", "MIN_CONFIDENCE"):
            monkeypatch.delenv(k, raising=False)
        c = CFG.load(str(env))
        assert c.key == "abc" and c.secret == "xyz"
        assert c.live is True and c.execute_orders is True
        assert c.poll == 7 and c.min_conf == 0.7
        assert c.taker_fee == 0.0026

    def test_load_defaults_missing_file(self, tmp_path, monkeypatch):
        for k in ("KRAKEN_API_KEY", "KRAKEN_API_SECRET", "LIVE_TRADING",
                  "EXECUTE_ORDERS", "POLL_SECONDS", "MIN_CONFIDENCE"):
            monkeypatch.delenv(k, raising=False)
        c = CFG.load(str(tmp_path / "nope.env"))
        assert c.key == "" and c.live is False and c.poll == 30


class TestReconcile:
    def test_snapshot_and_order_state(self):
        api = FakeApi()
        s = RC.snapshot(api)
        assert "tx1" in s["orders"] and "tx2" in s["closed"]
        assert RC.order_state(api, "tx9") == {"status": "closed"}
        assert ("QueryOrders", {"txid": "tx9"}) in api.private_calls


class TestNonce:
    def test_monotonic(self, tmp_path):
        n = Nonce(tmp_path / "sub" / "nonce")
        a = n.next()
        b = n.next()
        assert b > a
        assert int((tmp_path / "sub" / "nonce").read_text()) == b

    def test_corrupt_file_resets(self, tmp_path):
        p = tmp_path / "nonce"
        p.write_text("garbage")
        n = Nonce(p)
        assert n.next() > 0


class TestPaperGuard:
    def test_read_only_passes(self):
        api = FakeApi()
        g = PaperGuard(api)
        assert g.private("Balance") == {"ZUSD": "100000"}
        assert g.public("OHLC") == {"XXBTZUSD": [], "last": 1}

    def test_blocked_raises(self):
        api = FakeApi()
        g = PaperGuard(api)
        with pytest.raises(PaperModeViolation, match="AddOrder"):
            g.private("AddOrder", {"pair": "XXBTZUSD"})


class TestCli:
    def _run(self, argv, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["krakenbot.cli"] + argv)
        return C.main()

    def test_status(self, monkeypatch, capsys):
        monkeypatch.setattr(C, "load", lambda: _cfg(live=False))
        self._run(["status"], monkeypatch)
        out = capsys.readouterr().out
        assert "live=False" in out and "execute_orders=False" in out

    def test_preflight_missing_creds(self, monkeypatch):
        monkeypatch.setattr(C, "load", lambda: _cfg(key="", secret=""))
        with pytest.raises(SystemExit, match="MISSING_KRAKEN_CREDENTIALS"):
            self._run(["preflight"], monkeypatch)

    def test_preflight_ok(self, monkeypatch, capsys):
        monkeypatch.setattr(C, "load", lambda: _cfg())
        monkeypatch.setattr(C, "Kraken", lambda c: FakeApi())
        self._run(["preflight"], monkeypatch)
        assert "KRAKEN_API_READY" in capsys.readouterr().out

    def test_journal(self, tmp_path, monkeypatch, capsys):
        j = Journal(tmp_path / "journal.jsonl")
        j.event("HELLO", x=1)
        monkeypatch.setattr(C, "load", lambda: _cfg())
        monkeypatch.setattr(C, "Journal", lambda: j)
        self._run(["journal"], monkeypatch)
        assert "HELLO" in capsys.readouterr().out

    def test_stop(self, monkeypatch):
        calls = []
        monkeypatch.setattr(C, "load", lambda: _cfg())
        monkeypatch.setattr(os, "system", lambda cmd: calls.append(cmd) or 0)
        self._run(["stop"], monkeypatch)
        assert calls and "pkill" in calls[0]

    def test_start_live_refused_when_not_live(self, monkeypatch):
        monkeypatch.setattr(C, "load", lambda: _cfg(live=False))
        with pytest.raises(SystemExit, match="LIVE_TRADING=false"):
            self._run(["start-live"], monkeypatch)


class TestWorker:
    def test_paper_path_delegates(self, tmp_path, monkeypatch):
        # live=False -> run_paper; stub it to prove delegation.
        seen = {}
        import krakenbot.worker as Wmod
        monkeypatch.setattr(Wmod, "run_paper",
                            lambda api, c, j, once=False: seen.update({"once": once}) or "paper")
        j = Journal(tmp_path / "journal.jsonl")
        assert W.run(FakeApi(), _cfg(), journal=j, once=True) == "paper"
        assert seen == {"once": True}

    def test_live_path_once_with_fake_api(self, tmp_path, monkeypatch):
        # Live loop with execute_orders=True on a fake API: one pass, no orders
        # (score below min_conf on flat data -> OPPORTUNITY_REJECTED).
        rows = _rows(n=60)
        api = FakeApi(ohlc_rows=rows)
        j = Journal(tmp_path / "journal.jsonl")
        monkeypatch.setattr(W, "pairs", lambda api: ["XXBTZUSD"])
        monkeypatch.setattr(W, "ohlc", lambda api, pair, interval: rows)
        W.run(api, _cfg(live=True, execute_orders=True), journal=j, once=True)
        text = (tmp_path / "journal.jsonl").read_text()
        assert "START" in text
        assert "OPPORTUNITY_REJECTED" in text or "PAIR_ERROR" in text

    def test_live_path_worker_error_once(self, tmp_path, monkeypatch):
        # Balance call raises -> WORKER_ERROR event, once=True returns.
        class BadApi(FakeApi):
            def private(self, m, d=None):
                raise RuntimeError("boom")
        j = Journal(tmp_path / "journal.jsonl")
        W.run(BadApi(), _cfg(live=True, execute_orders=True), journal=j, once=True)
        assert "WORKER_ERROR" in (tmp_path / "journal.jsonl").read_text()


class TestPaperWorkerHelpers:
    def test_export_settings(self, tmp_path):
        from krakenbot.paper_worker import export_settings, load_champion, load_best_so_far
        c = _cfg()
        export_settings(tmp_path, c)
        j = json.loads((tmp_path / "hard_limits.json").read_text())
        assert j["hard"]["taker_fee"] == 0.0026
        assert j["strategy"]["min_conf"] == 0.62
        genome, sid = load_champion(tmp_path, c, Journal(tmp_path / "j.jsonl"))
        assert genome is None and sid == "builtin"
        assert load_best_so_far(tmp_path) == (None, None)
        (tmp_path / "best_so_far.json").write_text(json.dumps(
            {"genome": {"w_trend": 0.5}, "ts": 1, "incumbent_id": "x",
             "promoted": False, "test_fitness": 0.1, "guard": {}}))
        genome, meta = load_best_so_far(tmp_path)
        assert genome == {"w_trend": 0.5} and meta["incumbent_id"] == "x"
        (tmp_path / "best_so_far.json").write_text("not json")
        assert load_best_so_far(tmp_path) == (None, None)
