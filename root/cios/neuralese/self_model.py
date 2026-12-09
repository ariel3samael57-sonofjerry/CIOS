"""Self-model SM-1: evidence-gated updater (descriptive only)."""
import json
def load(path):
    with open(path) as f: return json.load(f)
def update(current, evidence):
    if not evidence or "ref" not in evidence: raise ValueError("evidence required")
    new = current.copy(); new.update(evidence["data"]); new["evidence_ref"] = evidence["ref"]
    return new
def validate(m):
    for k in ("capabilities","failures","goals","uncertainty","outcomes"): assert k in m
    assert "guard" not in m and "utility" not in m and "shutdown" not in m
