"""Coverage tests for krakenbot.research (nightly paper strategy research).

No network, no keys, no live switch: data comes from synthetic OHLC
written to tmp dirs, and all state paths are monkeypatched to tmp.
"""

import json
import math
import random
from pathlib import Path

import pytest

from krakenbot import research as R
from krakenbot.replay import default_config


def _rows(closes, t0=1_700_000_000, step=300):
    return [[t0 + i * step, repr(c), repr(c), repr(c), repr(c), "0", "10", 1]
            for i, c in enumerate(closes)]


def _feats_for(price_path, n=120):
    """Synthetic bar_features-like feats: one pair, trending then flat."""
    from krakenbot.replay import bar_features
    closes = [100.0 + 0.05 * i for i in range(n)]  # steady uptrend
    closes += [100.0 + 0.05 * (n - 1)] * 20
    r5 = _rows(closes)
    r15 = _rows(closes, step=900)
    feats = bar_features(r5, r15)
    return feats, closes


def _incumbent():
    return {"id": "test-inc", "signal_filter": dict(R.FILTER_DEFAULTS),
            "policy": {k: R.POLICY_DEFAULTS[k] for k in R.BOUNDS["policy"]}}


class TestClipMutate:
    def test_clip(self):
        p = {"signal_filter": {"atr_min": 99.0, "streak": 99, "nope": 1.0},
             "policy": {"trail": -5.0, "max_hold_s": "bad", "winner_gain": 10.0}}
        out = R.clip_params(p)
        assert out["signal_filter"]["atr_min"] == 0.006  # clipped to hi
        assert out["signal_filter"]["streak"] == 6
        assert "nope" not in out["signal_filter"]
        assert out["policy"]["trail"] == 0.003  # clipped to lo
        assert "max_hold_s" not in out["policy"]  # unparseable dropped
        assert out["policy"]["winner_gain"] == 10.0

    def test_clip_empty(self):
        assert R.clip_params(None) == {"signal_filter": {}, "policy": {}}
        assert R.clip_params({}) == {"signal_filter": {}, "policy": {}}

    def test_mutate_stays_in_bounds(self):
        rng = random.Random(42)
        base = _incumbent()
        for _ in range(20):
            cand = R.mutate(base, rng)
            for grp, b in R.BOUNDS.items():
                for k, (lo, hi) in b.items():
                    if k in cand[grp]:
                        assert lo <= cand[grp][k] <= hi

    def test_random_cand_in_bounds(self):
        rng = random.Random(1)
        cand = R.random_cand(rng)
        for grp, b in R.BOUNDS.items():
            for k in b:
                assert k in cand[grp]

    def test_lesson_variants(self):
        base = _incumbent()
        audit = {"worst_conditions": [{"condition": "atr_pct [0, 0.002)"},
                                      {"condition": "mom15 [0, 0.005)"}]}
        out = R.lesson_variants(base, audit)
        assert len(out) == 4  # atr + mom + trail + max_hold
        assert out[0]["signal_filter"]["atr_min"] > base["signal_filter"]["atr_min"]
        assert out[1]["signal_filter"]["mom15_min"] > base["signal_filter"]["mom15_min"]
        assert R.lesson_variants(base, {}) == R.lesson_variants(base, None)
        assert len(R.lesson_variants(base, {})) == 2  # only trail + max_hold

    def test_ai_variants_disabled(self, monkeypatch):
        monkeypatch.setenv("KRAKENBOT_RESEARCH_AI", "0")
        assert R.ai_variants(_incumbent(), []) == []
        monkeypatch.setenv("KRAKENBOT_RESEARCH_AI", "1")
        monkeypatch.setattr(R, "MODEL_BIN", Path("/nonexistent/cios-model"))
        assert R.ai_variants(_incumbent(), []) == []


class TestHelpers:
    def test_atomic_and_read_json(self, tmp_path):
        p = tmp_path / "sub" / "x.json"
        R._atomic(p, '{"a": 1}')
        assert json.loads(p.read_text()) == {"a": 1}
        assert R._read_json(p, {}) == {"a": 1}
        assert R._read_json(tmp_path / "no.json", {"d": 1}) == {"d": 1}
        bad = tmp_path / "bad.json"
        bad.write_text("nope")
        assert R._read_json(bad, 5) == 5

    def test_cid(self):
        a = R._cid({"x": 1})
        assert a.startswith("c-") and len(a) == 12
        assert R._cid({"x": 1}) == a
        assert R._cid({"x": 2}) != a

    def test_windows(self):
        feats, _ = _feats_for(None)
        fmap = {"XXBTZUSD": feats}
        wins = R.windows(fmap, n=3)
        assert len(wins) == 3
        assert sum(len(w["XXBTZUSD"]) for w in wins) == len(feats)
        assert R.windows({}) == []
        assert R.windows(fmap, n=3, start=10 ** 12) == []  # start past all bars

    def test_beats_branches(self):
        def val(total, trades, mdd, per):
            return {"total": total, "trades": trades, "mdd": mdd,
                    "windows": [{"total_incl_unrealized": t, "trades": 6}
                                for t in per]}
        inc = val(100.0, 30, 0.01, [30.0, 30.0, 40.0])
        assert R.beats(val(0, 5, 0.0, [0, 0, 0]), inc) == (False, "too_few_trades")
        thin = {"total": 0, "trades": 20, "mdd": 0.0,
                "windows": [{"total_incl_unrealized": 1, "trades": 2},
                            {"total_incl_unrealized": 1, "trades": 9},
                            {"total_incl_unrealized": 1, "trades": 9}]}
        assert R.beats(thin, inc) == (False, "thin_window")
        assert R.beats(val(50.0, 20, 0.0, [10.0, 10.0, 10.0]), inc)[1] == "not_better_in_2_of_3_windows"
        assert R.beats(val(90.0, 20, 0.0, [40.0, 40.0, 10.0]), inc)[1] == "not_better_total"
        assert R.beats(val(200.0, 20, 0.05, [80.0, 80.0, 40.0]), inc)[1] == "worse_drawdown"
        assert R.beats(val(200.0, 20, 0.01, [80.0, 80.0, 40.0]), inc) == (True, "ok")


class TestIncumbent:
    def test_incumbent_defaults(self, tmp_path, monkeypatch):
        monkeypatch.setattr(R, "PARAMS", tmp_path / "no-params.json")
        inc = R.incumbent()
        assert inc["id"] == "v1.1.0-default"
        assert inc["signal_filter"]["atr_min"] == R.FILTER_DEFAULTS["atr_min"]

    def test_incumbent_promoted(self, tmp_path, monkeypatch):
        p = tmp_path / "paper_params.json"
        p.write_text(json.dumps({"id": "c-abc", "signal_filter": {"atr_min": 0.005},
                                 "policy": {"trail": 0.01}}))
        monkeypatch.setattr(R, "PARAMS", p)
        inc = R.incumbent()
        assert inc["id"] == "c-abc"
        assert inc["signal_filter"]["atr_min"] == 0.005
        assert inc["policy"]["trail"] == 0.01


class TestEvaluateValidate:
    def test_evaluate_and_validate(self):
        feats, closes = _feats_for(None)
        fmap = {"XXBTZUSD": feats}
        cmap = {"XXBTZUSD": closes}
        inc = _incumbent()
        out = R.evaluate(inc, fmap, cmap, {}, {})
        assert out["trades"] >= 0
        assert "win_rate" in out and "max_drawdown_marked" in out
        wins = R.windows(fmap, n=3)
        v = R.validate(inc, wins, cmap, {}, {})
        assert v["trades"] == sum(w["trades"] for w in v["windows"])
        assert "score" in v and "mdd" in v

    def test_load_data(self, tmp_path, monkeypatch):
        # Synthetic OHLC cache dir + meta.json.
        ohlc_dir = tmp_path / "ohlc"
        ohlc_dir.mkdir()
        closes = [100.0 + 0.05 * i for i in range(150)]
        for pair in ("XXBTZUSD", "XETHZUSD"):
            for iv, step in ((5, 300), (15, 900)):
                rows = _rows(closes, step=step)
                with open(ohlc_dir / ("%s_%d.csv" % (pair, iv)), "w") as fh:
                    fh.write("ts,open,high,low,close,vwap,volume,count\n")
                    for r in rows:
                        fh.write(",".join(str(x) for x in r) + "\n")
        meta = tmp_path / "meta.json"
        meta.write_text(json.dumps({"pairs": ["XXBTZUSD", "XETHZUSD"],
                                    "slippage": {"XXBTZUSD": 0.001}}))
        monkeypatch.setattr(R, "OHLC", ohlc_dir)
        monkeypatch.setattr(R, "META", meta)
        feats, closes_out, slip = R.load_data(days=30, now=1_700_000_000 + 150 * 300)
        assert set(feats) == {"XXBTZUSD", "XETHZUSD"}
        assert slip == {"XXBTZUSD": 0.001}
        assert all(len(v) > 0 for v in feats.values())


class TestPromoteAndReports:
    def test_promote(self, tmp_path, monkeypatch):
        monkeypatch.setattr(R, "PARAMS", tmp_path / "paper_params.json")
        monkeypatch.setattr(R, "BACKUPS", tmp_path / "backups")
        s = {"id": "c-xyz", "signal_filter": {"atr_min": 0.004},
             "policy": {"trail": 0.008}}
        R.promote(s, 1_700_000_000)
        saved = json.loads((tmp_path / "paper_params.json").read_text())
        assert saved["id"] == "c-xyz" and saved["promoted_ts"] == 1_700_000_000
        # Second promote with an existing params file backs it up.
        R.promote(dict(s, id="c-abc"), 1_700_000_100)
        backups = list((tmp_path / "backups").glob("paper_params-*.json"))
        assert len(backups) == 1
        assert json.loads(backups[0].read_text())["id"] == "c-xyz"

    def test_write_research_md(self, tmp_path, monkeypatch):
        monkeypatch.setattr(R, "RESEARCH_MD", tmp_path / "research.md")
        summary = {"incumbent": "v1", "incumbent_val": {"total": 10.0, "trades": 5,
                                                        "win_rate": 0.6},
                   "candidates": 3, "passed_validation": 1, "promoted": None}
        results = [{"id": "c-1", "score": 1.5, "total": 20.0, "trades": 6,
                    "win_rate": 0.5, "why": "ok"}]
        R.write_research_md(summary, results, [{"id": "c-2", "status": "shadowing",
                                                "span_h": 3.5}])
        text = (tmp_path / "research.md").read_text()
        assert "c-1" in text and "shadowing" in text
        R.write_research_md(summary, [], [])  # empty shadow_report branch
        assert "none" in (tmp_path / "research.md").read_text()

    def test_write_audit(self, tmp_path, monkeypatch):
        monkeypatch.setattr(R, "INSIGHTS", tmp_path / "insights.json")
        monkeypatch.setattr(R, "LESSONS", tmp_path / "lessons.md")
        res = {"label": "test label", "entry_signals": {"n": 10, "precision": 0.5,
                                                        "fp_rate": 0.5, "avg_net_pct": 0.1},
               "all_bars": {"precision": 0.4},
               "components": {"momentum": {"n": 5, "precision": 0.6, "fp_rate": 0.4,
                                           "avg_net_pct": 0.2}},
               "shadow_flags": {"rsi": None},
               "worst_conditions": [{"condition": "atr_pct [0, 0.002)", "n": 60,
                                     "fp_rate": 0.8, "avg_net_pct": -0.5}]}
        R.write_audit(res)
        assert json.loads((tmp_path / "insights.json").read_text())["signal_audit"]["label"] == "test label"
        assert "signal-audit:start" in (tmp_path / "lessons.md").read_text()
        # Second write replaces the old block instead of duplicating it.
        R.write_audit(res)
        assert (tmp_path / "lessons.md").read_text().count("signal-audit:start") == 1


class TestAudit:
    def test_audit_synthetic(self, monkeypatch):
        feats, closes = _feats_for(None)
        monkeypatch.setattr(R, "load_data",
                            lambda days=7, now=None: ({"XXBTZUSD": feats},
                                                     {"XXBTZUSD": closes}, {}))
        res = R.audit(days=7, now=1_700_000_000 + 200 * 300)
        assert res["days"] == 7
        assert "entry_signals" in res and "components" in res
        assert "worst_conditions" in res and "per_pair" in res
        assert res["label"].startswith("signal is a true positive")


class TestRunResearch:
    def _patch_state(self, tmp_path, monkeypatch):
        for name in ("LEADERBOARD", "SHADOW", "HISTORY", "RESEARCH_MD", "INSIGHTS"):
            monkeypatch.setattr(R, name, tmp_path / (name.lower() + (".jsonl" if name == "HISTORY" else ".json")))
        monkeypatch.setattr(R, "PARAMS", tmp_path / "paper_params.json")
        monkeypatch.setattr(R, "MINS", tmp_path / "mins.json")
        monkeypatch.setattr(R, "BACKUPS", tmp_path / "backups")

    def test_no_data(self, tmp_path, monkeypatch):
        self._patch_state(tmp_path, monkeypatch)
        monkeypatch.setattr(R, "load_data", lambda days=7, now=None: ({}, {}, {}))
        assert R.run_research(now=1_700_000_000) == {"status": "no_data"}

    def test_full_run(self, tmp_path, monkeypatch):
        self._patch_state(tmp_path, monkeypatch)
        feats, closes = _feats_for(None)
        monkeypatch.setattr(R, "load_data",
                            lambda days=7, now=None: ({"XXBTZUSD": feats},
                                                     {"XXBTZUSD": closes}, {}))
        summary = R.run_research(n_mut=2, n_rand=1, seed=7, now=1_700_000_000,
                                 use_ai=False)
        assert summary["candidates"] >= 4  # mut(2) + rand(1) + lessons(2), minus dups
        assert summary["incumbent"] == "v1.1.0-default"
        assert summary["best"] is not None
        assert (tmp_path / "leaderboard.json").exists()
        assert (tmp_path / "history.jsonl").exists()


class TestMain:
    def test_main_audit_no_bus(self, tmp_path, monkeypatch):
        monkeypatch.setattr(R, "INSIGHTS", tmp_path / "insights.json")
        monkeypatch.setattr(R, "LESSONS", tmp_path / "lessons.md")
        monkeypatch.setattr(R, "audit", lambda days=7, now=None: {
            "entry_signals": {"n": 1}, "worst_conditions": [
                {"condition": "x", "fp_rate": 0.5, "n": 3, "avg_net_pct": -0.1}],
            "label": "l", "components": {}, "shadow_flags": {},
            "all_bars": {"precision": 0.5}})
        assert R.main(["audit", "--no-bus"]) == 0
        assert (tmp_path / "insights.json").exists()

    def test_main_run_no_bus(self, tmp_path, monkeypatch):
        monkeypatch.setattr(R, "run_research", lambda **kw: {"status": "ok"})
        assert R.main(["run", "--no-bus", "--no-ai"]) == 0

    def test_main_unknown_cmd(self, monkeypatch):
        assert R.main(["bogus", "--no-bus"]) == 0

    def test_main_bus_error_swallowed(self, tmp_path, monkeypatch):
        monkeypatch.setattr(R, "audit", lambda days=7, now=None: {
            "entry_signals": {"n": 1}, "worst_conditions": [], "label": "l",
            "components": {}, "shadow_flags": {}, "all_bars": {"precision": 0.5}})
        monkeypatch.setattr(R, "INSIGHTS", tmp_path / "insights.json")
        monkeypatch.setattr(R, "LESSONS", tmp_path / "lessons.md")
        import krakenbot.research_bus as rb
        monkeypatch.setattr(rb, "cycle", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("bus down")))
        assert R.main(["audit"]) == 0  # bus error recorded, not raised
