"""Coverage tests for krakenbot.evolve.runner (evolution loop).

Only pure helpers, the gate, the genome/spread strategy fns, checkpoint
I/O and a small end-to-end evolve() are exercised here. No network, no
Skynet subprocess (SK.run_ops is stubbed), no bot restart, no live
trading. The botlib wiring is unavailable in the pytest env
(BOTLIB_OK is False), so the botlib paths are covered via their
fail-closed branches.
"""

import json
import math
import os
import random
import resource
import signal
import time
from pathlib import Path

import pytest

from krakenbot.evolve import runner as RN
from krakenbot.evolve.backtest import Dataset, PairData
from krakenbot.evolve.effects import declare
from krakenbot.evolve.genome import baseline_genome


def _rows(n, base=100.0, step=300, t0=1_700_000_000, drift=0.0008):
    out = []
    for i in range(n):
        c = base * (1 + drift * i + 0.0004 * (i % 7))
        out.append([t0 + i * step, repr(c), repr(c), repr(c), repr(c), "0", "10", 1])
    return out


def _dataset(n_pairs=2, n5=300, n15=100):
    pairs = []
    for k, name in enumerate(["XXBTZUSD", "XETHZUSD"][:n_pairs]):
        base = 60000.0 if k == 0 else 2000.0
        pairs.append(PairData(name, _rows(n5, base=base), _rows(n15, base=base, step=900),
                              slip=0.001))
    return Dataset(pairs)


def _metrics(net=0.05, fitness=1.0, entries=10, maxdd=0.02):
    return {"net": net, "fitness": fitness, "entries": entries, "maxdd": maxdd,
            "sharpe": 1.0, "sharpe_seg": 0.5, "sortino_seg": 0.6, "closed": 8,
            "win_rate": 0.6, "profit_factor": 1.5}


class TestCapMemory:
    def test_cap_memory(self, monkeypatch):
        seen = {}
        monkeypatch.setattr(resource, "getrlimit", lambda r: (0, resource.RLIM_INFINITY))
        monkeypatch.setattr(resource, "setrlimit",
                            lambda r, lim: seen.update({"r": r, "lim": lim}))
        RN.cap_memory(450)
        assert seen["lim"][0] == 450 * 1024 * 1024


class TestReadBotSettings:
    def test_defaults(self, tmp_path):
        hard, strat = RN.read_bot_settings(tmp_path)
        assert hard == dict(RN.DEFAULT_HARD) and strat == {}

    def test_from_file(self, tmp_path):
        (tmp_path / "hard_limits.json").write_text(json.dumps(
            {"hard": dict(RN.DEFAULT_HARD, taker_fee=0.001),
             "strategy": {"min_conf": 0.7}}))
        hard, strat = RN.read_bot_settings(tmp_path)
        assert hard["taker_fee"] == 0.001 and strat["min_conf"] == 0.7


class TestLoadDataset:
    def test_load_dataset(self, monkeypatch):
        rows5 = _rows(300)
        rows15 = _rows(100, step=900)
        monkeypatch.setattr(RN.D, "load_csv",
                            lambda pair, iv: rows5 if iv == 5 else rows15)
        monkeypatch.setattr(RN.D, "load_meta",
                            lambda: {"pairs": ["XXBTZUSD"], "slippage": {}})
        ds = RN.load_dataset(now=1_700_000_000 + 300 * 300)
        assert len(ds.pairs) == 1 and ds.pairs[0].name == "XXBTZUSD"
        # Empty rows -> pair skipped.
        monkeypatch.setattr(RN.D, "load_csv", lambda pair, iv: [])
        assert len(RN.load_dataset(meta={"pairs": ["XXBTZUSD"]}).pairs) == 0


class TestRngJson:
    def test_roundtrip(self):
        rnd = random.Random(42)
        blob = RN._rng_to_json(rnd)
        rnd2 = RN._rng_from_json(blob)
        assert rnd.random() == rnd2.random()
        assert blob["ver"] == 3


class TestJsonableMetrics:
    def test_inf_nan(self):
        out = RN._jsonable_metrics({"a": float("inf"), "b": float("nan"),
                                    "c": -float("inf"), "d": 1.5, "e": None})
        assert out == {"a": "inf", "b": "nan", "c": "-inf", "d": 1.5, "e": None}
        assert RN._jsonable_metrics(None) == {}


class TestCheckpoints:
    def test_save_load_roundtrip(self, tmp_path):
        p = tmp_path / "ckpt.json"
        with declare("fs.evolve"):
            RN.save_checkpoint(p, {"version": 1, "population": [{"w_trend": 0.2}]})
        got = RN.load_checkpoint(p)
        assert got["population"] == [{"w_trend": 0.2}]
        assert RN.load_checkpoint(tmp_path / "no.json") is None
        assert RN.load_checkpoint(None) is None
        bad = tmp_path / "bad.json"
        bad.write_text("nope")
        assert RN.load_checkpoint(bad) is None
        wrong_ver = tmp_path / "wv.json"
        wrong_ver.write_text(json.dumps({"version": 2, "population": [{}]}))
        assert RN.load_checkpoint(wrong_ver) is None
        empty_pop = tmp_path / "ep.json"
        empty_pop.write_text(json.dumps({"version": 1, "population": []}))
        assert RN.load_checkpoint(empty_pop) is None

    def test_save_none_path(self):
        RN.save_checkpoint(None, {})  # no-op, no effect needed
        RN.write_best_so_far(None, {})

    def test_write_best_so_far(self, tmp_path):
        p = tmp_path / "best.json"
        with declare("fs.evolve"):
            RN.write_best_so_far(p, {"genome": {"w_trend": 0.2}, "ts": 1})
        assert json.loads(p.read_text())["genome"] == {"w_trend": 0.2}


class TestBudget:
    def test_budget(self):
        b = RN.EvolveBudget(time.time() + 60)
        assert b.remaining() > 0 and not b.expired()
        assert b.expired(need=3600) is True
        assert b.typical() == 2.0
        b.record(1.0)
        b.record(3.0)
        b.record(2.0)
        assert b.typical() == 2.0
        b.record(-1.0)  # ignored
        assert len(b.samples) == 3
        b.stop = True
        assert b.expired()


class TestStopHandlers:
    def test_install_restore(self):
        prev = RN._install_stop_handlers()
        try:
            assert signal.getsignal(signal.SIGTERM) is not prev.get(signal.SIGTERM)
        finally:
            RN._restore_stop_handlers(prev)
        assert signal.getsignal(signal.SIGTERM) is prev.get(signal.SIGTERM)

    def test_request_stop(self):
        RN._STOP = False
        RN.request_stop()
        assert RN._STOP is True
        RN._STOP = False


class TestRound:
    def test_round(self):
        out = RN._round({"a": 1.123456789, "b": float("inf"), "c": float("nan"),
                         "d": [1.123456, "x", 2], "e": 5, "f": "s"})
        assert out["a"] == 1.123457
        assert out["b"] == "inf" and out["c"] == "nan"
        assert out["d"] == [1.1235, "x", 2]
        assert out["e"] == 5 and out["f"] == "s"


class TestPostmortem:
    def test_load(self, tmp_path):
        assert RN.load_postmortem_suggestions(tmp_path) is None
        bad = tmp_path / "postmortem_suggestions.json"
        bad.write_text("[1,2]")
        assert RN.load_postmortem_suggestions(tmp_path) is None
        bad.write_text("nope")
        assert RN.load_postmortem_suggestions(tmp_path) is None
        bad.write_text(json.dumps({"genes": {"w_trend": 0.3}, "risk": 0.5,
                                   "deltas": {"live": True}}))
        out = RN.load_postmortem_suggestions(tmp_path)
        assert out["genes"] == {"w_trend": 0.3}
        assert "risk" not in out  # top-level hard-limit key is stripped


class TestJsonable:
    def test_jsonable(self):
        out = RN._jsonable({"a": [1, float("inf"), {"b": float("nan")}], "c": (1, 2)})
        assert out == {"a": [1, "inf", {"b": "nan"}], "c": [1, 2]}
        assert RN._jsonable(5) == 5


class TestLoadPaperTrades:
    def test_load(self, tmp_path):
        (tmp_path / "data").mkdir()
        (tmp_path / "data" / "journal.jsonl").write_text(
            '{"event": "SIGNAL", "pair": "XXBTZUSD", "ts": 1}\n'
            '{"event": "PAPER_EXIT", "pair": "XXBTZUSD", "pnl": -12.5, "ts": 2,'
            ' "entry": 60000, "exit": 59000, "reason": "stop_loss"}\n'
            '{"event": "PAPER_EXIT", "pair": "XETHZUSD", "pnl": 5.0, "ts": 3}\n'
            'not json "PAPER_EXIT"\n'
            '{"event": "OTHER", "pair": "XXBTZUSD"}\n')
        trades = RN._load_paper_trades(tmp_path)
        assert len(trades) == 2
        assert trades[0]["asset"] == "XXBTZUSD" and trades[0]["pnl"] == -12.5
        assert trades[0]["strategy"] == "kraken_paper"
        assert RN._load_paper_trades(tmp_path / "missing") == []


class TestSelfAnalysis:
    def test_unavailable(self, tmp_path, capsys):
        # BOTLIB_OK is False in the pytest env -> fail-closed branch.
        assert RN.BOTLIB_OK is False
        out = RN._run_self_analysis(tmp_path, tmp_path)
        assert out["status"] == "botlib unavailable"


class TestKrakenOhlc:
    def test_fallback_to_closes(self, monkeypatch):
        ds = _dataset()
        monkeypatch.setattr(RN.D, "load_csv", lambda pair, iv: [])
        monkeypatch.setattr(RN.D, "trim_lookback", lambda rows, iv, days=14, now=None: rows)
        out = RN._kraken_ohlc(ds, 14, 1_700_000_000 + 300 * 300)
        assert set(out) == {"XXBTZUSD", "XETHZUSD"}
        ohlc, slip = out["XXBTZUSD"]
        assert ohlc["close"] == ohlc["high"] == ohlc["low"]
        assert slip == 0.001

    def test_aligned_rows(self, monkeypatch):
        ds = _dataset()
        rows5 = _rows(300, base=60000.0)
        monkeypatch.setattr(RN.D, "load_csv", lambda pair, iv: rows5 if iv == 5 else [])
        monkeypatch.setattr(RN.D, "trim_lookback", lambda rows, iv, days=14, now=None: rows)
        out = RN._kraken_ohlc(ds, 14, 1_700_000_000 + 300 * 300)
        ohlc, _ = out["XXBTZUSD"]
        assert len(ohlc["close"]) == 300 and ohlc["pair"] == ["XXBTZUSD"] * 300


class TestFindOffset:
    def test_find_offset(self):
        full = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        assert RN._find_offset(full, [3.0, 4.0, 5.0]) == 2
        assert RN._find_offset(full, full) == 0
        assert RN._find_offset(full, []) == 0
        assert RN._find_offset(full, [9.0]) == 0
        assert RN._find_offset([1.0], [1.0, 2.0]) == 0


class TestDigAndSnapshot:
    def test_dig(self):
        d = {"a": {"b": [10, 20, 30]}, "x": 1}
        assert RN._dig(d, "a", "b", 1) == 20
        assert RN._dig(d, "a", "b", 9) is None
        assert RN._dig(d, "x", "y") is None
        assert RN._dig(d, "missing") is None
        assert RN._dig([1, 2], 0) == 1

    def test_snapshot_summary(self):
        snap = {"generated_at": "2026-11-29",
                "sources": {
                    "fear-greed": {"ok": True, "data": {"latest": {"value": 72}}},
                    "coingecko": {"ok": True, "data": {"bitcoin": {"price_usd": 60000}}},
                    "yahoo-sp500": {"ok": False, "data": {}},
                    "defillama-stablecoins": {"ok": True, "data": {"total_usd": 1e11}},
                }}
        farside = {"btc": {"ok": True, "data": {"total": 123.4}},
                   "eth": {"ok": False, "data": {}}}
        s = RN._snapshot_summary(snap, farside)
        assert s["n_ok"] == 3 and s["n_failed"] == 1
        assert s["values"]["fear_greed"] == 72
        assert s["values"]["btc_usd"] == 60000
        assert s["values"]["stablecoins_total_usd"] == 1e11
        assert s["values"]["etf_flow_btc_usd_m"] == 123.4
        assert s["values"]["etf_flow_eth_ok"] is False
        assert s["generated_at"] == "2026-11-29"
        assert RN._snapshot_summary(None, None)["n_ok"] == 0


class TestRefreshFreeSnapshot:
    def test_datasources_unavailable(self, tmp_path):
        assert RN.DATASOURCES_OK is False
        out = RN._refresh_free_snapshot(tmp_path, allow_network=True)
        assert out == {"status": "datasources unavailable"}


class TestPairAsset:
    def test_pair_asset(self):
        assert RN._pair_asset("XXBTZUSD") == "BTC"
        assert RN._pair_asset("XETHZUSD") == "ETH"
        assert RN._pair_asset("XXRPZUSD") == "XRP"
        assert RN._pair_asset("SOLUSD") == "SOL"
        assert RN._pair_asset("XDGUSD") == "DOGE"


class TestSpreadAssetFn:
    def test_spread_fn(self, monkeypatch):
        # Stub botlib indicators.zscore (botlib is unavailable in pytest).
        import statistics

        def zscore(xs, lookback):
            out = []
            for i, x in enumerate(xs):
                if i < lookback - 1:
                    out.append(None)
                else:
                    w = xs[i - lookback + 1:i + 1]
                    mu = statistics.mean(w)
                    sd = statistics.pstdev(w) or 1e-12
                    out.append((x - mu) / sd)
            return out

        monkeypatch.setattr(RN, "_bindicators",
                            type("M", (), {"zscore": staticmethod(zscore)})())
        fn = RN._spread_asset_fn(20, 2.0, 0.5)
        assert fn.factory == "rel_spread" and fn.params == {}
        # Spread ramps up then flat: z goes positive -> short, then fades -> flat.
        spread = [0.0] * 20 + [0.1 * i for i in range(20)] + [2.0] * 20
        sig = fn({"close": spread})
        assert len(sig) == len(spread)
        assert all(s in (-1, 0, 1) for s in sig)
        assert sig[-1] == 0  # flat tail -> |z| < exit -> flat
        assert -1 in sig  # the ramp produced a short


class TestGenomeStrategyFn:
    def test_fn(self):
        ds = _dataset()
        pd = ds.pairs[0]
        g = baseline_genome({})
        fn = RN._genome_strategy_fn(pd, g, dict(RN.DEFAULT_HARD), {})
        assert callable(fn)
        ohlc = {"close": [float(x) for x in pd.c]}
        sig = fn(ohlc)
        assert len(sig) == len(pd.c)
        assert all(s in (0, 1) for s in sig)
        # Sliced calls answer by offset.
        sub = {"close": [float(x) for x in pd.c[100:150]]}
        sig2 = fn(sub)
        assert sig2 == sig[100:150]


class TestBotlibValidateGenome:
    def test_unavailable(self):
        ds = _dataset()
        out = RN._botlib_validate_genome(ds, baseline_genome({}),
                                         dict(RN.DEFAULT_HARD), 14, 1_700_000_000)
        assert out["pass"] is False
        assert "botlib unavailable" in out["reasons"][0]
        assert out["checks_skipped"] == ["all (botlib unavailable)"]


class TestGate:
    def _gate(self, **kw):
        cand = baseline_genome({})
        inc = baseline_genome({})
        cand_test = _metrics()
        inc_test = _metrics(net=0.0, fitness=0.0, entries=5)
        cand_val = {"net": 0.01}
        base = dict(cand=cand, inc=inc, cand_test=cand_test, inc_test=inc_test,
                    cand_val=cand_val, fee=0.0026, skynet_ok=(True, "ok"))
        base.update(kw)
        return RN.gate(**base)

    def test_pass(self):
        g = self._gate()
        assert g["python_validate"] is True
        assert g["skynet_validate"] is True
        assert g["oos_margin"] is True and g["oos_positive"] is True
        assert g["oos_trades"] is True and g["oos_drawdown"] is True
        assert g["val_positive"] is True
        assert g["not_incumbent"] is False  # identical genomes
        assert g["botlib_validate"] is False  # no botlib result -> fail closed
        assert g["rel_breakdown_ok"] is True

    def test_failures(self):
        g = self._gate(cand_test=_metrics(net=-0.01, fitness=-1.0, entries=1,
                                          maxdd=0.5),
                       cand_val={"net": -0.01}, skynet_ok=(False, "bad"),
                       botlib_result={"pass": True, "reasons": []},
                       rel_breakdown_ok=False)
        assert g["skynet_validate"] is False
        assert g["oos_margin"] is False and g["oos_positive"] is False
        assert g["oos_trades"] is False and g["oos_drawdown"] is False
        assert g["val_positive"] is False
        assert g["botlib_validate"] is True
        assert g["botlib_reason"] == "pass"
        assert g["rel_breakdown_ok"] is False
        assert "advisory" in g["rel_breakdown_reason"]

    def test_invalid_genome(self):
        g = self._gate(cand={"w_trend": 99.0})
        assert g["python_validate"] is False
        assert g["not_incumbent"] is True


class TestBestPerClass:
    def test_best_per_class(self):
        results = [
            {"pass": True, "label": "a", "spec": {"strategy_class": "swing"},
             "metrics": {"net": 0.05, "profit_factor": 1.2, "n_trades": 10}},
            {"pass": True, "label": "b", "spec": {"strategy_class": "swing"},
             "metrics": {"net": 0.03, "profit_factor": 1.1, "n_trades": 8}},
            {"pass": True, "label": "c", "spec": {"family": "unknown_fam"},
             "metrics": {"net": 0.09, "profit_factor": 2.0, "n_trades": 4}},
            {"pass": False, "label": "d", "spec": {"strategy_class": "swing"},
             "metrics": {"net": 0.99}},
            {"pass": True, "label": "e", "spec": {"strategy_class": "scalp"},
             "metrics": {}},
        ]
        best = RN._best_per_class(results)
        assert best["swing"]["label"] == "a"
        assert best["unclassed"]["label"] == "c"  # no class, no registry -> unclassed
        assert "scalp" not in best  # no net metric
        assert RN._best_per_class([]) == {}


class TestActiveAndProcesses:
    def test_active_strategy(self, tmp_path):
        assert RN.active_strategy(tmp_path) is None
        (tmp_path / "active.json").write_text(json.dumps({"strategy": "champ-9"}))
        assert RN.active_strategy(tmp_path) == "champ-9"
        (tmp_path / "active.json").write_text("broken")
        assert RN.active_strategy(tmp_path) is None

    def test_bot_processes(self):
        out = RN.bot_processes()
        assert set(out) == {"paper", "live"}
        assert all(isinstance(v, list) for v in out.values())

    def test_restart_refuses_live(self, monkeypatch):
        monkeypatch.setattr(RN, "bot_processes",
                            lambda: {"paper": ["1"], "live": ["2"]})
        with declare("bot.restart.paper"):
            ok, why = RN.restart_paper_bot()
        assert ok is False and "start-live" in why

    def test_restart_requires_effect(self, monkeypatch):
        monkeypatch.setattr(RN, "bot_processes",
                            lambda: {"paper": [], "live": []})
        with pytest.raises(Exception):
            RN.restart_paper_bot()

    def test_fmt_et(self):
        assert RN.fmt_et(1_700_000_000).startswith("2023-11-14")


class TestFailureLedger:
    def test_append_gate_rejections_noop(self, tmp_path):
        assert RN.FAILURE_OK is False
        assert RN._append_gate_rejections(tmp_path, [({"a": 1}, "bad")]) == 0
        assert RN._append_gate_rejections(tmp_path, []) == 0

    def test_failure_cycle_unavailable(self, tmp_path):
        out = RN._failure_cycle(tmp_path, tmp_path)
        assert out["status"] == "failure_analysis unavailable"
        assert out["disabled_families"] == [] and out["n_failures"] == 0

    def test_failure_ledger_path(self, tmp_path):
        assert RN._failure_ledger_path(tmp_path).name.endswith(".jsonl")


class TestEvolve:
    def test_small_evolve(self, tmp_path, monkeypatch):
        ds = _dataset()
        hard = dict(RN.DEFAULT_HARD)
        inc = baseline_genome({})
        base = baseline_genome({})

        def fake_run_ops(ops):
            out = []
            for op in ops:
                if op[0] == "mutate":
                    g = dict(op[1])
                    g["w_trend"] = min(0.5, g.get("w_trend", 0.28) + 0.01)
                    out.append(g)
                elif op[0] == "cross":
                    out.append(dict(op[1]))
                elif op[0] == "validate":
                    out.append((True, "ok"))
                else:
                    raise ValueError(op[0])
            return out

        monkeypatch.setattr(RN.SK, "run_ops", fake_run_ops)
        res = RN.evolve(ds, hard, inc, base, pop=4, gens=1, seed=7,
                        budget_s=600, checkpoint_path=None, resume=False,
                        log=lambda *a: None)
        assert res["candidate"] is not None
        assert res["generations"] == 1
        assert res["evaluated"] >= 1
        assert len(res["history"]) == 1
        assert res["candidate_val"]["fitness"] is not None
        assert res["seed"] == 7 and res["resumed"] is False

    def test_evolve_with_suggestion(self, tmp_path, monkeypatch):
        ds = _dataset()
        hard = dict(RN.DEFAULT_HARD)
        inc = baseline_genome({})
        base = baseline_genome({})
        monkeypatch.setattr(RN.SK, "run_ops", lambda ops: [dict(op[1]) for op in ops])
        res = RN.evolve(ds, hard, inc, base, pop=3, gens=1, seed=3,
                        budget_s=600, checkpoint_path=None, resume=False,
                        suggested={"genes": {"w_trend": 0.35}},
                        log=lambda *a: None)
        assert res["evaluated"] >= 1
        assert res["candidate"]["w_trend"] is not None


class TestRowAndReport:
    def _summary(self):
        m = _metrics()
        return {
            "started": 1_700_000_000, "elapsed_s": 42.0, "seed": 7,
            "pairs": 2, "bars": 300, "lookback_days": 14,
            "generations": 1, "evaluated": 4, "resumed": False, "early_stop": False,
            "segments": {"train": ("2023-11-14", "2023-11-20", 150),
                         "val": ("2023-11-20", "2023-11-23", 75),
                         "test": ("2023-11-23", "2023-11-26", 75)},
            "hard_limits": dict(RN.DEFAULT_HARD),
            "incumbent_id": "baseline", "incumbent": baseline_genome({}),
            "candidate": baseline_genome({}),
            "incumbent_metrics": {"test": dict(m), "val": dict(m), "train": dict(m)},
            "candidate_metrics": {"test": dict(m), "val": dict(m), "train": dict(m)},
            "guard": {"python_validate": True, "oos_margin": False},
            "self_analysis": {"n_live_trades": 0, "directives": []},
            "botlib_validate": {"pass": False, "pairs": [], "reasons": ["unavailable"],
                                "checks_ran": [], "checks_skipped": ["all"]},
            "botlib_strategies": [], "botlib_best_validated": None,
            "botlib_best_per_class": {},
            "news_filter": {}, "social_filter": {},
            "failure_analysis": {"n_failures": 0, "trade_failures_appended": 0,
                                 "disabled_families": [], "rules_applied": [],
                                 "rules_noted": [], "rules_skipped_beyond_top_n": 0},
            "gate_rejections_appended": 0,
            "daily_candidates": [], "daily_best_validated": None,
            "daily_best_per_class": {}, "daily_notes": [],
            "free_snapshot": {}, "daily_context": {}, "valuation_costs": {},
            "rel_breakdown": {},
            "promoted": None, "restart": False,
            "history": [{"gen": 0, "best_wf_fitness": 0.5, "best_net": 0.01}],
            "cpu_s": 10.0, "peak_rss_mb": 100.0, "cache_bytes": 1000000,
            "effects": ["fs.data", "fs.evolve"],
        }

    def test_row(self):
        m = _metrics()
        row = RN._row("Incumbent", m)
        assert "| Incumbent |" in row and "+5.000%" in row
        m2 = dict(m, closed=0, profit_factor="inf")
        assert "n/a" in RN._row("X", m2)

    def test_write_report(self, tmp_path):
        p = tmp_path / "report.md"
        RN.write_report(self._summary(), p)
        text = p.read_text()
        assert "# Kraken bot evolution report" in text
        assert "no promotion; incumbent kept" in text
        assert "## Promotion gate" in text
        assert "## botlib false-positive gate" in text
        assert "| w_trend |" in text
