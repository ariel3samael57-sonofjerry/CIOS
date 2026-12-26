"""Paper entry filters added in 1.1.0 (PAPER ONLY; the live worker never imports this).

Built from the 2026-11-23 signal audit of the 1.0.0 paper week
(Nov 16-23, 2026): 74% of entry signals were false positives net of fees,
and almost every losing trade gave back the 0.52% round-trip taker fee.
These gates only BLOCK paper entries; they never size up, never touch
exits, hard limits, keys, the paper/live switch or order code.

Gates (all must pass):
  min_edge_atr     5m ATR% >= atr_min (moves too small to beat round-trip fees)
  min_edge_range   20-bar 5m range >= range_min
  weak_trend15     15m momentum >= mom15_min (weak higher-timeframe trend)
  loss_cooldown    no new entry on a pair for loss_cooldown s after a losing exit
  streak_pause     after `streak` consecutive losing exits, pause streak_pause s
  pair_cold        pair lost on its last `pair_n` trades: pause pair_pause s
"""

from __future__ import annotations

import json
import os
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")

VERSION = "1.1.0"

DEFAULTS = {
    "atr_min": 0.0030,
    "range_min": 0.012,
    "mom15_min": 0.010,
    "loss_cooldown": 3600,
    "streak": 3,
    "streak_pause": 3600,
    "pair_n": 3,
    "pair_pause": 6 * 3600,
    "rsi_overbought": 70.0,
    "bb_overbought": 1.0,          # percent_b >= 1.0 is above the upper band
    "fng_extreme_fear": 20.0,
    "weak_conf": 0.62,
    "block_hours_et": [16, 20],    # research high-FP window, America/New_York
    "momentum_reasons": ["momentum", "breakout_volatility", "multi_timeframe_trend"],
}


class SignalFilter:
    def __init__(self, params=None, state_path=None, enabled=True):
        self.p = dict(DEFAULTS)
        self.p.update(params or {})
        self.enabled = bool(enabled)
        self.state_path = Path(state_path) if state_path else None
        self.last_loss_ts = {}
        self.pair_hist = {}
        self.streak = 0
        self.last_exit_ts = 0.0
        self._load()

    # ---- persistence (so a paper restart keeps cooldowns) ---------------
    def _load(self):
        if not self.state_path or not self.state_path.exists():
            return
        try:
            j = json.loads(self.state_path.read_text())
        except Exception:
            return
        self.last_loss_ts = {k: float(v) for k, v in (j.get("last_loss_ts") or {}).items()}
        self.pair_hist = {k: [[float(a), bool(b)] for a, b in v][-10:]
                          for k, v in (j.get("pair_hist") or {}).items()}
        self.streak = int(j.get("streak") or 0)
        self.last_exit_ts = float(j.get("last_exit_ts") or 0.0)

    def save(self):
        if not self.state_path:
            return
        try:
            self.state_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.state_path.with_suffix(".tmp")
            tmp.write_text(json.dumps({
                "version": VERSION, "last_loss_ts": self.last_loss_ts,
                "pair_hist": self.pair_hist, "streak": self.streak,
                "last_exit_ts": self.last_exit_ts, "updated": time.time(),
            }, indent=1, sort_keys=True))
            os.replace(tmp, self.state_path)
        except OSError:
            pass

    # ---- gates -----------------------------------------------------------
    def check(self, pair, a, b, snap, now=None, score=None, reasons=None, fng=None):
        """Return a block reason string, or None if the entry may proceed."""
        if not self.enabled:
            return None
        now = time.time() if now is None else float(now)
        p = self.p
        atr_pct = (snap or {}).get("atr_pct")
        if atr_pct is None or float(atr_pct) < p["atr_min"]:
            return "min_edge_atr"
        if float(a.get("range", 0.0)) < p["range_min"]:
            return "min_edge_range"
        if float(b.get("mom", 0.0)) < p["mom15_min"]:
            return "weak_trend15"
        if now - self.last_loss_ts.get(pair, -1e18) < p["loss_cooldown"]:
            return "loss_cooldown"
        if p["streak"] and self.streak >= p["streak"] and now - self.last_exit_ts < p["streak_pause"]:
            return "streak_pause"
        hist = self.pair_hist.get(pair) or []
        n = int(p["pair_n"])
        if n and len(hist) >= n and not any(w for _, w in hist[-n:]) \
                and now - hist[-1][0] < p["pair_pause"]:
            return "pair_cold"
        # 4-8 PM ET high false-positive window (research hour_et [16, 20)).
        hours = p.get("block_hours_et") or [16, 20]
        try:
            start, end = int(hours[0]), int(hours[1])
            if start <= datetime.fromtimestamp(now, ET).hour < end:
                return "hour_et_16_20"
        except (TypeError, ValueError, OSError, OverflowError):
            pass
        # Overbought momentum/breakout longs: RSI > 70 or above upper Bollinger.
        why = list(reasons or [])
        mom_keys = p.get("momentum_reasons") or DEFAULTS["momentum_reasons"]
        is_mom = (not why) or any(r in mom_keys for r in why)
        if is_mom:
            rsi_v = (snap or {}).get("rsi")
            pb = (snap or {}).get("percent_b")
            if rsi_v is not None and float(rsi_v) > float(p.get("rsi_overbought", 70.0)):
                return "rsi_overbought"
            if pb is not None and float(pb) >= float(p.get("bb_overbought", 1.0)):
                return "bb_overbought"
        # Extreme Fear blocks only weak min-confidence-only entries (<= 0.62).
        if score is not None and fng is not None:
            try:
                fv = float(fng.get("value", 50) if isinstance(fng, dict) else fng)
            except (TypeError, ValueError):
                fv = 50.0
            try:
                sc = float(score)
            except (TypeError, ValueError):
                sc = 0.0
            if fv <= float(p.get("fng_extreme_fear", 20.0)) and sc <= float(p.get("weak_conf", 0.62)):
                return "extreme_fear_weak"
        return None

    def record_exit(self, pair, pnl, now=None):
        now = time.time() if now is None else float(now)
        win = float(pnl) > 0
        if win:
            self.streak = 0
        else:
            self.streak += 1
            self.last_loss_ts[pair] = now
        self.last_exit_ts = now
        self.pair_hist.setdefault(pair, []).append([now, win])
        self.pair_hist[pair] = self.pair_hist[pair][-10:]
        self.save()


def from_env(state_path=None):
    """Paper worker factory. KRAKENBOT_SIGNAL_FILTER=off disables all gates."""
    off = os.environ.get("KRAKENBOT_SIGNAL_FILTER", "on").strip().lower() in ("0", "off", "false", "no")
    return SignalFilter(state_path=state_path, enabled=not off)
