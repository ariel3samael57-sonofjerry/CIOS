"""LLM advisor for the Kraken evolve loop (Adam, 2026-11-30: all evolves use
the LLM backend).

Role: read the run's own self-analysis directives + failure-ledger summary
and propose a small set of genome gene targets/deltas, in exactly the
postmortem-suggestions format the evolve loop already understands.

Safety, by construction:
- ONE cios-model call per run, small max_tokens, hard timeout. The call
  goes through botlib.model_call, i.e. the quota chain (xai excluded).
- The proposal is validated by genome.apply_suggestions() (clipped to
  SPEC, hard-limit keys stripped, size_scale can only shrink) and must
  differ from the incumbent to be seeded.
- The seeded genome then competes in the GA like any other seed and can
  only be promoted by passing the full gate (out-of-sample, profit
  factor, walk-forward, Bonferroni, cost-fragility, perturbation,
  Skynet + botlib validation). A bad LLM idea dies in the gate.
- Any failure (model down, bad JSON, invalid proposal) returns None and
  the run continues exactly as before. The advisor never blocks evolve.
"""

from __future__ import annotations

import json
import time

from .effects import require
from .genome import SPEC, apply_suggestions

MAX_CALLS_PER_RUN = 1
MAX_TOKENS = 600
TIMEOUT_S = 180
MAX_GENE_CHANGES = 8
HARD_LIMIT_KEYS = ("daily_loss", "max_positions", "max_pos", "risk", "taker_fee",
                   "live", "execute_orders", "key", "secret")


def _spec_text():
    parts = []
    for name, s in SPEC.items():
        if s[0] == "float":
            parts.append("%s: %.3g-%.3g" % (name, s[1], s[2]))
        else:
            parts.append("%s: [%s]" % (name, ",".join(str(o) for o in s[1])))
    return "; ".join(parts)


def _directives_text(self_analysis):
    d = (self_analysis or {}).get("directives") or {}
    if not isinstance(d, dict):
        return str(d)[:600]
    out = []
    for k in ("drop", "focus"):
        v = d.get(k)
        if v:
            out.append("%s: %s" % (k, ", ".join(str(x) for x in v)))
    for fix in (d.get("fix") or [])[:4]:
        if isinstance(fix, dict):
            out.append("fix %s: %s -> %s" % (
                fix.get("strategy", "?"),
                str(fix.get("pattern", ""))[:160],
                str(fix.get("suggestion", ""))[:160]))
    return "; ".join(out)


def _failure_text(failure_cycle):
    fc = failure_cycle or {}
    parts = []
    if fc.get("n_failures") is not None:
        parts.append("%s failures in ledger" % fc.get("n_failures"))
    if fc.get("disabled_families"):
        parts.append("disabled families: %s" % ", ".join(fc["disabled_families"]))
    for r in (fc.get("rules_noted") or [])[:3]:
        if isinstance(r, dict):
            parts.append("noted: %s -> %s" % (str(r.get("rule", ""))[:120],
                                              str(r.get("action", ""))[:120]))
    return "; ".join(parts)


def build_prompt(incumbent, self_analysis, failure_cycle, fee):
    return (
        "You are tuning a paper-trading crypto bot strategy genome. "
        "Reply with JSON only, no prose.\n"
        "Current genome: %s\n"
        "Self-analysis directives from live paper trades: %s\n"
        "Failure analysis: %s\n"
        "Gene bounds (only these genes may change; values must stay in range): %s\n"
        "Rules: reply ONLY {\"genes\": {...}, \"deltas\": {...}, \"rationale\": \"...\"}. "
        "Use at most %d gene changes total across genes+deltas. Prefer small deltas on the "
        "weights of signals that are losing, and tighten sl/tp/cooldown when the ledger shows "
        "losing regimes or bad hours. Never include hard limits (daily_loss, max_positions, "
        "max_pos, risk, taker_fee, live, execute_orders, key, secret) -- they are not genes. "
        "Rationale under 200 characters."
        % (json.dumps(incumbent, sort_keys=True),
           _directives_text(self_analysis) or "none",
           _failure_text(failure_cycle) or "none",
           _spec_text(), MAX_GENE_CHANGES)
    )


def extract_json(text):
    """Best-effort JSON object extraction (same rules as botlib.model_call)."""
    if not text or not isinstance(text, str):
        return None
    s = text.strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    start = s.find("{")
    end = s.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        obj = json.loads(s[start:end + 1])
    except Exception:
        return None
    return obj if isinstance(obj, dict) else None


def _clean_suggestions(obj):
    """Strip hard-limit keys and non-SPEC genes; return a suggestions dict or None."""
    if not isinstance(obj, dict):
        return None
    genes = obj.get("genes") or {}
    deltas = obj.get("deltas") or {}
    if not isinstance(genes, dict):
        genes = {}
    if not isinstance(deltas, dict):
        deltas = {}
    clean_genes = {}
    for k, v in genes.items():
        if (k in SPEC and k not in HARD_LIMIT_KEYS
                and isinstance(v, (int, float)) and not isinstance(v, bool)):
            clean_genes[k] = v
    clean_deltas = {}
    for k, v in deltas.items():
        if (k in SPEC and k not in HARD_LIMIT_KEYS
                and isinstance(v, (int, float)) and not isinstance(v, bool)):
            clean_deltas[k] = v
    if not clean_genes and not clean_deltas:
        return None
    if len(clean_genes) + len(clean_deltas) > MAX_GENE_CHANGES:
        return None
    out = {}
    if clean_genes:
        out["genes"] = clean_genes
    if clean_deltas:
        out["deltas"] = clean_deltas
    rationale = obj.get("rationale")
    if isinstance(rationale, str) and rationale.strip():
        out["rationale"] = rationale.strip()[:200]
    return out


def advise(incumbent, self_analysis, failure_cycle, fee, log=print,
           call_fn=None, started=None):
    """One LLM call; returns a validated suggestions dict, or None.

    call_fn(prompt) -> str|None is injectable for tests; the default is
    the shared cios-model wrapper (quota chain, xai excluded). Never
    raises for model/parse failures -- a bad or missing reply just means
    the run continues without LLM input.
    """
    require("subprocess.llm")
    if started is not None and time.time() - started > 600:
        log("LLM advisor: run already >10 min in; skipping to protect the budget")
        return None
    prompt = build_prompt(incumbent, self_analysis, failure_cycle, fee)
    if call_fn is not None:
        try:
            text = call_fn(prompt)
        except Exception as exc:  # noqa: BLE001 - advisor never blocks evolve
            log("LLM advisor: model call failed (%s: %s)"
                % (type(exc).__name__, str(exc)[:120]))
            return None
        obj = extract_json(text) if text else None
    else:
        try:
            from botlib import model_call as _model
        except Exception:
            log("LLM advisor: model_call unavailable; skipping")
            return None
        text = _model.call_model(prompt, max_tokens=MAX_TOKENS,
                                 timeout=TIMEOUT_S, log=log)
        if not text:
            log("LLM advisor: no reply from backend; continuing without it")
            return None
        obj = _model.extract_json(text)
    sug = _clean_suggestions(obj)
    if sug is None:
        log("LLM advisor: reply had no usable gene suggestions; continuing without it")
        return None
    biased = apply_suggestions(incumbent, sug, fee)
    if biased is None or biased == incumbent:
        log("LLM advisor: suggestions produced no valid new genome; continuing without it")
        return None
    log("LLM advisor: %d gene changes proposed (%s)"
        % (len(sug.get("genes", {})) + len(sug.get("deltas", {})),
           sug.get("rationale", "")[:120]))
    return sug
