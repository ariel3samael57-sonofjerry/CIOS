"""Tests for krakenbot-postmortem (PAPER trades only). No network, no keys."""
from __future__ import annotations

import gzip
import json
import time
from pathlib import Path

import pytest

from conftest import BIN, load_script


@pytest.fixture
def pm(tmp_path, monkeypatch):
    mod = load_script("cios_postmortem_t", BIN / "krakenbot-postmortem")
    bot = tmp_path / "bot"
    ohlc = tmp_path / "data" / "ohlc"
    knowledge = tmp_path / "knowledge"
    state = tmp_path / "state"
    backups = tmp_path / "backups"
    for p in (bot / "data" / "evolve", ohlc, knowledge, state, backups):
        p.mkdir(parents=True, exist_ok=True)
    journal = bot / "data" / "journal.jsonl"
    monkeypatch.setattr(mod, "BOT_DIR", bot)
    monkeypatch.setattr(mod, "CIOS", tmp_path)
    monkeypatch.setattr(mod, "KNOWLEDGE", knowledge)
    monkeypatch.setattr(mod, "STATE", state)
    monkeypatch.setattr(mod, "BACKUPS", backups)
    monkeypatch.setattr(mod, "OHLC_ROOT", tmp_path / "data")
    monkeypatch.setattr(mod, "LESSONS", knowledge / "trading-lessons.md")
    monkeypatch.setattr(mod, "INSIGHTS", state / "trading-insights.json")
    monkeypatch.setattr(mod, "SUGGESTIONS", bot / "data" / "evolve" / "postmortem_suggestions.json")
    monkeypatch.setattr(mod, "JOURNAL", journal)
    monkeypatch.setattr(mod, "PAPER_STATE", bot / "data" / "paper_state.json")
    monkeypatch.setattr(mod, "HARD_LIMITS", bot / "data" / "evolve" / "hard_limits.json")
    monkeypatch.setattr(mod, "LOCK_PATH", tmp_path / "postmortem.lock")
    monkeypatch.setattr(mod, "MODEL_BIN", tmp_path / "no-such-cios-model")
    monkeypatch.setattr(mod, "MIN_TRADES_FOR_SUGGESTIONS", 5)
    mod._OHLC_CACHE.clear()
    return mod, tmp_path, journal


def ev(ts, event, **kw):
    row = {"ts": ts, "event": event}
    row.update(kw)
    return row


def write_journal(path: Path, events):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(e) + "\n" for e in events))
    return path


def write_ohlc(root: Path, pair: str, interval: int, rows):
    d = root / "ohlc"
    d.mkdir(parents=True, exist_ok=True)
    safe = "".join(ch for ch in pair if ch.isalnum())
    p = d / ("%s_%d.csv" % (safe, interval))
    lines = ["ts,open,high,low,close,vwap,volume,count"]
    for r in rows:
        ts, o, h, l, c, v = r
        lines.append("%s,%s,%s,%s,%s,%s,%s,1" % (ts, o, h, l, c, c, v))
    p.write_text("\n".join(lines) + "\n")
    return p


def t0():
    return 1_794_860_000  # mid November 2026-ish


def test_clip_and_apply_suggestions_ignore_hard_limits(pm):
    mod, _, _ = pm
    base = dict(mod.DEFAULT_GENOME)
    sug = {
        "genes": {
            "sl": 0.08,            # above hi -> clip to 0.05
            "size_scale": 1.5,     # above hi and above parent -> stay at parent 1.0 then clip
            "daily_loss": 0.5,     # hard limit: ignored
            "live": True,
            "key": "secret",
        },
        "deltas": {"min_conf": 0.1, "cooldown_bars": 2},
    }
    out = mod.apply_gene_suggestions(base, sug, fee=0.0026)
    assert out is not None
    assert "daily_loss" not in out and "live" not in out and "key" not in out
    assert out["sl"] == pytest.approx(0.05)
    assert out["size_scale"] == pytest.approx(1.0)  # may not rise
    assert out["min_conf"] == pytest.approx(0.72)
    assert out["cooldown_bars"] == 3
    # shrinking size_scale is allowed
    shrunk = mod.apply_gene_suggestions(base, {"genes": {"size_scale": 0.5}}, 0.0026)
    assert shrunk["size_scale"] == pytest.approx(0.5)


def test_reconstruct_fifo_and_fee_gross(pm):
    mod, _, _ = pm
    ts = t0()
    events = [
        ev(ts, "START", live=False, execute_orders=False, mode="paper", strategy="builtin"),
        ev(ts + 1, "SIGNAL", pair="AAAUSD", score=0.7, qty=2, reasons=["momentum"], strategy="builtin"),
        ev(ts + 2, "PAPER_POSITION", pair="AAAUSD", qty=2, entry=100.0),
        ev(ts + 3, "SIGNAL", pair="AAAUSD", score=0.7, qty=1, reasons=["momentum"], strategy="builtin"),
        ev(ts + 4, "PAPER_POSITION", pair="AAAUSD", qty=1, entry=110.0),  # second open (wouldn't happen in bot, but FIFO)
        ev(ts + 10, "PAPER_EXIT", pair="AAAUSD", reason="take_profit", pnl=1.0, fee=0.05, exit=101.0, qty=2, entry=100.0),
        ev(ts + 11, "PAPER_EXIT", pair="AAAUSD", reason="stop_loss", pnl=-0.4, fee=0.03, exit=109.0, qty=1, entry=110.0),
    ]
    closed, open_stubs = mod.reconstruct_trades(events, fee=0.0026)
    assert len(closed) == 2 and not open_stubs
    assert closed[0]["entry"] == 100.0 and closed[0]["gross"] == pytest.approx(2.0)
    assert closed[0]["fee"] == pytest.approx(2 * 100 * 0.0026 + 0.05)
    assert closed[1]["entry"] == 110.0 and closed[1]["reason"] == "stop_loss"


def test_cause_tags_cover_all_rules(pm):
    mod, tmp, _ = pm
    sl, tp = 0.012, 0.024
    ts = t0()
    # OHLC for STOPUSD: stop hit then recovers; also a wide entry bar (vol spike)
    # bars every 300s
    rows = []
    price = 100.0
    for i in range(40):
        t = ts - (40 - i) * 300
        rows.append((t, price, price + 0.2, price - 0.2, price, 10))
    # entry bar with huge range (vol spike)
    rows.append((ts, 100, 108, 99, 100, 80))
    # hold: dips to 98.7 (stop 1.2%) then
    rows.append((ts + 300, 100, 100.1, 98.7, 98.8, 10))  # stop fill ~98.8
    # recovery after exit
    for i in range(1, 8):
        p = 99 + i * 0.4
        rows.append((ts + 300 + i * 300, p, p + 0.2, p - 0.1, p, 10))
    write_ohlc(tmp / "data", "STOPUSD", 5, rows)

    # 15m downtrend for AGAINSTUSD
    rows15 = []
    for i in range(20):
        p = 120 - i * 1.0
        rows15.append((ts - (20 - i) * 900, p, p + 0.5, p - 0.5, p, 5))
    write_ohlc(tmp / "data", "AGAINSTUSD", 15, rows15)

    # HOLDUSD: ran to +5% then exited flat after 5 hours
    hold_rows = []
    for i in range(10):
        hold_rows.append((ts - (10 - i) * 300, 50, 50.1, 49.9, 50, 5))
    hold_rows.append((ts, 50, 50.2, 49.9, 50, 5))
    for i in range(1, 61):
        p = 50 + min(i, 20) * 0.125  # peaks near 52.5 (+5%) then stays
        if i > 20:
            p = 52.5 - (i - 20) * 0.06  # gives back toward 50
        hold_rows.append((ts + i * 300, p, p + 0.05, p - 0.05, p, 5))
    write_ohlc(tmp / "data", "HOLDUSD", 5, hold_rows)

    def tag_of(**kw):
        trade = {
            "pair": "XXX", "strategy": "builtin", "reasons": ["momentum"],
            "shadow": {}, "pnl": -0.1, "gross": -0.05, "fee": 0.02, "slip_est": 0.0,
            "reason": "stop_loss", "hold_sec": 600, "mfe": None, "mae": None,
            "mom_15m": None, "mom_5m": None, "recovered_after_exit": False,
            "vol_spike": False, "entry": 100, "exit": 98.8, "entry_ts": ts, "exit_ts": ts + 600,
        }
        trade.update(kw)
        return mod.tag_causes(trade, kw.pop("_recent", []) if False else kw.get("_recent", []), sl, tp)

    # against trend
    t = {"pair": "AGAINSTUSD", "reasons": ["momentum"], "shadow": {}, "pnl": -0.2,
         "gross": -0.15, "fee": 0.02, "slip_est": 0, "reason": "stop_loss", "hold_sec": 300,
         "mfe": None, "mae": None, "mom_15m": -0.05, "mom_5m": -0.01,
         "recovered_after_exit": False, "vol_spike": False, "entry": 100, "exit": 99, "entry_ts": ts, "exit_ts": ts + 300}
    assert "entered_against_trend" in mod.tag_causes(t, [], sl, tp)

    # stop too tight + recovery + vol spike
    t2 = dict(t)
    t2.update({"pair": "STOPUSD", "reasons": ["multi_timeframe_trend", "momentum"],
               "mom_15m": 0.02, "mom_5m": 0.01, "recovered_after_exit": True,
               "reason": "stop_loss", "mae": 0.013, "vol_spike": True,
               "shadow": {"indicators": {"atr_pct": 0.02, "rvol": 3.0}},
               "pnl": -1.0, "gross": -1.0, "fee": 0.05})
    tags = mod.tag_causes(t2, [], sl, tp)
    assert "stop_too_tight_noise" in tags
    assert "low_liquidity_vol_spike" in tags

    # fee eaten edge: gross positive, net negative
    t3 = dict(t)
    t3.update({"reasons": ["multi_timeframe_trend"], "mom_15m": 0.02, "mom_5m": 0.01,
               "reason": "trailing_stop", "pnl": -0.02, "gross": 0.05, "fee": 0.07,
               "recovered_after_exit": False, "vol_spike": False})
    assert "fee_slippage_eaten_edge" in mod.tag_causes(t3, [], sl, tp)

    # held too long (gave back MFE)
    t4 = dict(t)
    t4.update({"reasons": ["multi_timeframe_trend"], "mom_15m": 0.02, "mom_5m": 0.01,
               "reason": "trailing_stop", "hold_sec": 5 * 3600, "mfe": 0.05, "pnl": -0.01,
               "gross": -0.01, "fee": 0.01, "entry": 50, "exit": 50.1})
    assert "held_too_long" in mod.tag_causes(t4, [], sl, tp)

    # overtrading: previous exit on same pair 2 minutes earlier
    prev = {"pair": "AAAUSD", "exit_ts": ts - 120}
    t5 = dict(t)
    t5.update({"pair": "AAAUSD", "reasons": ["multi_timeframe_trend"], "mom_15m": 0.02,
               "entry_ts": ts, "exit_ts": ts + 300, "pnl": -0.1, "gross": -0.1, "fee": 0.01})
    assert "overtrading" in mod.tag_causes(t5, [prev], sl, tp)

    # signal conflict
    t6 = dict(t)
    t6.update({"reasons": ["multi_timeframe_trend", "breakout_volatility", "mean_reversion"],
               "mom_15m": 0.02, "mom_5m": 0.01, "pnl": -0.1, "gross": -0.1, "fee": 0.01})
    assert "signal_conflict" in mod.tag_causes(t6, [], sl, tp)


def test_end_to_end_writes_lessons_insights_suggestions(pm):
    mod, tmp, journal = pm
    ts = t0()
    # 6 closed losing/winning trades so suggestions can fire (min=5)
    events = [
        ev(ts - 10, "START", live=False, execute_orders=False, mode="paper", strategy="builtin"),
    ]
    pairs = ["AAAUSD", "BBBUSD", "CCCUSD", "DDDUSD", "EEEUSD", "FFFUSD"]
    for i, pair in enumerate(pairs):
        entry_ts = ts + i * 200
        events += [
            ev(entry_ts, "SIGNAL", pair=pair, score=0.7, qty=1,
               reasons=["momentum", "breakout_volatility", "mean_reversion"], strategy="builtin",
               shadow={"indicators": {"atr_pct": 0.02, "rvol": 1.0}, "flags": {},
                       "fear_greed": {"value": 20, "classification": "Extreme Fear"}}),
            ev(entry_ts + 1, "PAPER_POSITION", pair=pair, qty=1, entry=100.0),
            ev(entry_ts + 400, "PAPER_EXIT", pair=pair,
               reason="stop_loss" if i < 5 else "take_profit",
               pnl=(-0.15 if i < 5 else 0.20), fee=0.08,
               exit=(99.0 if i < 5 else 102.0), qty=1, entry=100.0),
        ]
    # overtrading: last loser re-enters quickly after previous? already tight spacing
    write_journal(journal, events)
    (tmp / "bot" / "data" / "paper_state.json").write_text(json.dumps({
        "start_cash": 1000, "cash": 996, "realized": -0.55, "fees": 0.48,
        "trades": 6, "wins": 1, "positions": {},
    }))
    (tmp / "bot" / "data" / "evolve" / "hard_limits.json").write_text(json.dumps({
        "hard": {"taker_fee": 0.0026, "daily_loss": 0.03, "max_positions": 3, "max_pos": 0.2, "risk": 0.01},
        "strategy": {"min_conf": 0.62, "sl": 0.012, "tp": 0.024, "trail": 0.01, "cooldown": 300},
    }))
    result = mod.run(use_ai=False)
    assert result["n_closed"] == 6 and result["wins"] == 1 and result["losses"] == 5
    assert result["ai"] is False
    lessons = Path(result["lessons"]).read_text()
    assert "Closed paper trades: **6**" in lessons
    assert "fee/slippage eaten edge" in lessons or "signal conflict" in lessons
    insights = json.loads(Path(result["insights"]).read_text())
    assert insights["paper_only"] is True
    assert insights["n_closed"] == 6
    assert "key" not in json.dumps(insights).lower() or "hard_limits" in json.dumps(insights)
    # no secret-like fields
    blob = json.dumps(insights)
    for bad in ("api_key", "api_secret", "wallet", "private_key"):
        assert bad not in blob.lower()
    sug = json.loads(Path(result["suggestions_path"]).read_text())
    assert sug["paper_only"] is True and sug["hard_limits_untouched"] is True
    for k in sug.get("genes") or {}:
        assert k in mod.SPEC
        assert k not in mod.HARD_LIMIT_KEYS
    if sug.get("applied_genome"):
        g = sug["applied_genome"]
        assert set(g) == set(mod.SPEC)
        assert g["size_scale"] <= 1.0


def test_refuses_live_mode(pm):
    mod, tmp, journal = pm
    ts = t0()
    write_journal(journal, [
        ev(ts, "START", live=True, execute_orders=False, mode="live", strategy="builtin"),
    ])
    with pytest.raises(SystemExit) as ei:
        mod.run(use_ai=False)
    assert "refusing" in str(ei.value) and "paper" in str(ei.value).lower()
    assert not (tmp / "knowledge" / "trading-lessons.md").exists()


def test_loads_gzip_archive(pm):
    mod, tmp, journal = pm
    ts = t0()
    events = [
        ev(ts, "START", live=False, execute_orders=False, mode="paper"),
        ev(ts + 1, "SIGNAL", pair="OLDUSD", score=0.7, qty=1, reasons=["momentum"], strategy="builtin"),
        ev(ts + 2, "PAPER_POSITION", pair="OLDUSD", qty=1, entry=10.0),
        ev(ts + 50, "PAPER_EXIT", pair="OLDUSD", reason="legacy_close", pnl=-0.09, fee=0.02,
           exit=9.9, qty=1, entry=10.0),
    ]
    arch = tmp / "backups" / "krakenbot-journal-20261116T181211Z.jsonl.gz"
    with gzip.open(arch, "wt") as f:
        for e in events:
            f.write(json.dumps(e) + "\n")
    # live journal empty of trades
    write_journal(journal, [ev(ts + 100, "START", live=False, execute_orders=False, mode="paper")])
    src = mod.journal_sources(journal, tmp / "backups")
    evs = list(mod.iter_trade_events(src))
    closed, _ = mod.reconstruct_trades(evs, fee=0.0026)
    assert len(closed) == 1 and closed[0]["pair"] == "OLDUSD"


def test_ai_brief_has_numbers_not_account_fields(pm):
    mod, _, _ = pm
    trades = [{
        "pair": "AAAUSD", "strategy": "builtin", "timeframe": "5m_entry_15m_confirm",
        "regime": "mid_vol+fear", "pnl": -0.1, "fee": 0.02, "gross": -0.05,
        "reason": "stop_loss", "causes": ["fee_slippage_eaten_edge"], "reasons": ["momentum"],
        "entry_ts": t0(), "exit_ts": t0() + 300,
    }]
    stats = mod.bucket_stats(trades, 1000)
    from collections import Counter
    brief = mod._numeric_brief(trades, stats, Counter({"fee_slippage_eaten_edge": 1}),
                               {"notes": ["raise min_conf"]})
    assert "closed_trades=1" in brief
    assert "api_key" not in brief.lower() and "private_key" not in brief.lower()
    assert "paper_cash" not in brief and "cl_ord_id" not in brief
    assert "start_cash" not in brief
