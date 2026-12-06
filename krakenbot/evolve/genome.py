"""Strategy genome: mutable strategy parameters, never hard risk limits.

SPEC mirrors genome_rules.sky (the Skynet source of truth); a test asserts
the two agree. The paper bot uses validate_py() so it does not need Skynet
at start-up; the evolution loop requires BOTH validators to pass.
"""

from __future__ import annotations

import copy

HARD_LIMIT_KEYS = (
    "daily_loss", "max_positions", "max_pos", "risk", "taker_fee",
    "live", "execute_orders", "key", "secret", "base_url", "nonce_path",
)

# name -> ("float", lo, hi, sigma) | ("choice", [options])
SPEC = {
    "min_conf": ("float", 0.30, 0.95, 0.05),
    "w_trend": ("float", 0.0, 0.50, 0.05),
    "w_breakout": ("float", 0.0, 0.50, 0.05),
    "w_volume": ("float", 0.0, 0.50, 0.05),
    "w_meanrev": ("float", 0.0, 0.50, 0.05),
    "w_momentum": ("float", 0.0, 0.50, 0.05),
    "w_volregime": ("float", 0.0, 0.50, 0.05),
    "w_rsi": ("float", 0.0, 0.50, 0.05),
    "w_macd": ("float", 0.0, 0.50, 0.05),
    "w_ema_cross": ("float", 0.0, 0.50, 0.05),
    "w_atr": ("float", 0.0, 0.50, 0.05),
    "w_bbands": ("float", 0.0, 0.50, 0.05),
    "w_rvol": ("float", 0.0, 0.50, 0.05),
    "w_fng": ("float", 0.0, 0.50, 0.05),
    "breakout_mom": ("float", 0.001, 0.02, 0.002),
    "breakout_range": ("float", 0.002, 0.03, 0.003),
    "vr_min": ("float", 1.0, 2.5, 0.1),
    "z_lo": ("float", -3.5, -0.5, 0.2),
    "z_hi": ("float", -2.0, 0.0, 0.2),
    "volregime_range": ("float", 0.003, 0.04, 0.003),
    "mom_lb": ("choice", [6, 8, 10, 12, 16, 20, 24, 32]),
    "z_win": ("choice", [10, 14, 20, 30, 40, 60]),
    "vol_win": ("choice", [10, 14, 20, 30, 40, 60]),
    "sl": ("float", 0.004, 0.05, 0.003),
    "tp": ("float", 0.006, 0.10, 0.005),
    "trail": ("float", 0.003, 0.05, 0.003),
    "size_scale": ("float", 0.25, 1.0, 0.1),
    "cooldown_bars": ("choice", [0, 1, 2, 3, 6, 12]),
    # Correlation-matrix pair filter (evolve-candidate dimension only;
    # corr_max=1.0 disables the filter, reproducing incumbent behaviour).
    "corr_max": ("float", 0.50, 1.00, 0.05),
    "corr_win": ("choice", [20, 40, 60, 120, 240]),
}

# The 1.0.0 ensemble, expressed as a genome. Must reproduce strategies.ensemble.
DEFAULT_GENOME = {
    "min_conf": 0.62, "w_trend": 0.28, "w_breakout": 0.18, "w_volume": 0.16,
    "w_meanrev": 0.12, "w_momentum": 0.10, "w_volregime": 0.06,
    "w_rsi": 0.0, "w_macd": 0.0, "w_ema_cross": 0.0, "w_atr": 0.0,
    "w_bbands": 0.0, "w_rvol": 0.0, "w_fng": 0.0,
    "breakout_mom": 0.004, "breakout_range": 0.006, "vr_min": 1.15,
    "z_lo": -2.0, "z_hi": -0.8, "volregime_range": 0.01,
    "mom_lb": 12, "z_win": 20, "vol_win": 20,
    "sl": 0.012, "tp": 0.024, "trail": 0.010, "size_scale": 1.0, "cooldown_bars": 1,
    "corr_max": 1.0, "corr_win": 60,
}

# Config strategy fields the genome may override (never the hard limits).
STRATEGY_FROM_CONFIG = {"min_conf": "min_conf", "sl": "sl", "tp": "tp", "trail": "trail"}


def baseline_genome(strategy_settings: dict | None = None) -> dict:
    """Default genome, overlaid with the running bot's own strategy settings."""
    g = dict(DEFAULT_GENOME)
    s = strategy_settings or {}
    for gene, field in STRATEGY_FROM_CONFIG.items():
        if field in s:
            lo, hi = SPEC[gene][1], SPEC[gene][2]
            g[gene] = float(min(hi, max(lo, float(s[field]))))
    if "cooldown" in s:
        bars = int(round(float(s["cooldown"]) / 300.0))
        opts = SPEC["cooldown_bars"][1]
        g["cooldown_bars"] = min(opts, key=lambda o: abs(o - bars))
    return g


def complete_genome(g: dict | None) -> dict:
    """Fill any newly added genes with their default (0) weight.

    Used when loading an older sealed champion so a new optional gene does
    not invalidate the seal. Unknown keys and hard limits are left in place
    for validate_py to refuse. Does not write back to disk.
    """
    out = dict(DEFAULT_GENOME)
    if g:
        out.update(g)
    return out


def validate_py(g: dict, fee: float) -> tuple[bool, str]:
    """Python mirror of genome_rules.sky validate()."""
    if not isinstance(g, dict):
        return False, "genome must be a dict"
    g = complete_genome(g)
    for bad in HARD_LIMIT_KEYS:
        if bad in g:
            return False, "hard risk limit is not a gene: " + bad
    for name in g:
        if name not in SPEC:
            return False, "unknown gene: " + name
    for name, s in SPEC.items():
        if name not in g:
            return False, "missing gene: " + name
        v = g[name]
        if s[0] == "float":
            if type(v) is not float:
                return False, "gene must be float: " + name
            if v < s[1] or v > s[2]:
                return False, "gene out of bounds: " + name
        else:
            if type(v) is not int:
                return False, "gene must be int: " + name
            if v not in s[1]:
                return False, "gene not an allowed option: " + name
    if not g["z_lo"] < g["z_hi"]:
        return False, "z_lo must be below z_hi"
    if not g["tp"] > 2.0 * fee:
        return False, "take profit does not clear round-trip fee"
    return True, "ok"


def apply_genome(c, g: dict):
    """Return a copy of config c with strategy fields from g.

    Hard limits (daily_loss, max_positions, max_pos, taker_fee) are copied
    from c untouched. Per-trade risk can only shrink: risk = c.risk * size_scale
    with size_scale <= 1.
    """
    out = copy.copy(c)
    out.min_conf = float(g["min_conf"])
    out.sl = float(g["sl"])
    out.tp = float(g["tp"])
    out.trail = float(g["trail"])
    out.cooldown = int(g["cooldown_bars"]) * 300
    scale = min(1.0, max(0.0, float(g["size_scale"])))
    out.risk = float(c.risk) * scale
    return out


def hard_limits_of(c) -> dict:
    return {
        "daily_loss": float(c.daily_loss),
        "max_positions": int(c.max_positions),
        "max_pos": float(c.max_pos),
        "risk": float(c.risk),
        "taker_fee": float(getattr(c, "taker_fee", 0.0026)),
    }


def clip_gene(name: str, value):
    """Clip a value to SPEC. Choice genes snap to the nearest allowed option."""
    s = SPEC[name]
    if s[0] == "float":
        return float(min(s[2], max(s[1], float(value))))
    opts = s[1]
    try:
        v = int(round(float(value)))
    except (TypeError, ValueError):
        v = opts[0]
    if v in opts:
        return v
    return min(opts, key=lambda o: abs(o - v))


def apply_suggestions(genome: dict, suggestions: dict | None, fee: float = 0.0026) -> dict | None:
    """Apply postmortem gene targets/deltas, clipped to SPEC.

    suggestions is a dict with optional "genes" (absolute targets) and
    "deltas" (added to the parent). Hard-limit keys, live/execute flags,
    and unknown names are ignored. size_scale may only shrink versus the
    parent genome. Returns a validated genome, or None if it cannot be
    made valid. Does not write to disk and never touches config or keys.
    """
    if not isinstance(genome, dict) or not isinstance(suggestions, dict):
        return None
    out = complete_genome(genome)
    # Drop any hard-limit keys that somehow rode along on the parent.
    for bad in HARD_LIMIT_KEYS:
        out.pop(bad, None)
    genes = suggestions.get("genes") or suggestions.get("genome") or {}
    deltas = suggestions.get("deltas") or {}
    if not isinstance(genes, dict):
        genes = {}
    if not isinstance(deltas, dict):
        deltas = {}
    for k, v in genes.items():
        if k in SPEC and k not in HARD_LIMIT_KEYS:
            out[k] = clip_gene(k, v)
    for k, v in deltas.items():
        if k in SPEC and k not in HARD_LIMIT_KEYS:
            try:
                out[k] = clip_gene(k, float(out[k]) + float(v))
            except (TypeError, ValueError):
                out[k] = clip_gene(k, v)
    try:
        parent_scale = float(genome.get("size_scale", 1.0))
        out["size_scale"] = clip_gene("size_scale", min(float(out["size_scale"]), parent_scale))
    except (TypeError, ValueError):
        out["size_scale"] = clip_gene("size_scale", genome.get("size_scale", 1.0))
    if not out["z_lo"] < out["z_hi"]:
        out["z_lo"] = clip_gene("z_lo", float(out["z_hi"]) - 0.2)
    if not out["tp"] > 2.0 * fee:
        out["tp"] = clip_gene("tp", 2.0 * fee + 0.001)
    for name, s in SPEC.items():
        if s[0] == "float":
            out[name] = float(out[name])
        else:
            out[name] = int(out[name])
    ok, _why = validate_py(out, fee)
    return out if ok else None
