"""Trials record — the persistent memory of what the evolve loop tried.

Every candidate the loop tests gets one JSONL record::

    {at, family, params, pass, reasons, metrics}

The loop builds the sampler's ``tried`` argument from these records, so
it never re-tries a dead end and can bias away from families that keep
failing.  This is how the keep-trying rule learns from failure instead of
spinning: the gate filters, the record remembers, the sampler varies.
"""

import json
import os
import time

__all__ = ["record_trial", "load_trials"]


def record_trial(record_path, candidate_spec, validation_result):
    """Append one trial record to a JSONL file (created if needed).

    ``candidate_spec`` is a dict like ``{'family': ..., 'params': {...}}``
    (composite specs may carry ``'components'`` instead).  ``validation_result``
    is the dict from ``validate.validate_strategy`` (or any dict with
    ``pass`` / ``reasons`` / ``details``).  Returns the record written.
    """
    details = validation_result.get("details", {}) or {}
    full = details.get("full", {}) or {}
    metrics = {
        "n_trades": full.get("n_trades"),
        "net": full.get("net"),
        "profit_factor": full.get("profit_factor"),
        "out_of_sample_net": (details.get("out_of_sample", {}) or {})
        .get("out_of_sample", {}).get("net"),
        "walk_forward_efficiency": (details.get("walk_forward", {}) or {})
        .get("efficiency"),
        "bonferroni_p": (details.get("multiple_testing", {}) or {})
        .get("bonferroni_p"),
    }
    record = {
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "family": candidate_spec.get("family"),
        "params": candidate_spec.get("params") or {},
        "components": candidate_spec.get("components"),
        "pass": bool(validation_result.get("pass")),
        "reasons": list(validation_result.get("reasons", []) or []),
        "metrics": metrics,
    }
    parent = os.path.dirname(os.path.abspath(record_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(record_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return record


def load_trials(record_path):
    """Read trial records back.  Returns ``[]`` when the file does not
    exist.  Malformed lines are skipped."""
    if not os.path.exists(record_path):
        return []
    out = []
    with open(record_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out
