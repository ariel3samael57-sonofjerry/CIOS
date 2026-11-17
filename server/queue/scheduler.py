#!/usr/bin/env python3
"""Learned scheduler for the CIOS queue.

Outcome log: ~/cios/state/job-outcomes.jsonl (one JSON object per job run).
Nightly fit:  ~/cios/state/scheduler-scores.json (per-category scores).
Fixed rules (50/50 bot mix, load guard, caps, easy failed debugged first,
paper/testnet constraints) are enforced by the worker and planner; scores
only order jobs inside those rules. 10% exploration keeps scores from locking in.
"""
from __future__ import annotations

import json
import random
import re
import time
from pathlib import Path

HOME = Path.home()
STATE = HOME / "cios" / "state"
OUTCOMES = STATE / "job-outcomes.jsonl"
SCORES = STATE / "scheduler-scores.json"
LAST_MD = HOME / "cios" / "out" / "cios-queue" / "scheduler-last.md"
CYCLE_LOG = HOME / "cios" / "out" / "cios-queue" / "cycle.log"
EXPLORE = 0.10
DIMS = ("kind", "size", "backend", "milestone")


def log_outcome(rec: dict) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    blob = json.dumps(rec)
    if re.search(r"gsk_|sk-[A-Za-z0-9]{10}|AIza|github_pat_|ghp_|xai-", blob):
        return
    with OUTCOMES.open("a") as f:
        f.write(blob + "\n")


def _seed_from_cycle_log(c) -> list:
    """Bootstrap outcomes from cycle.log when the outcome log is new."""
    if not CYCLE_LOG.exists():
        return []
    out = []
    secs, backend = None, ""
    for ln in CYCLE_LOG.read_text(errors="replace").splitlines():
        m = re.search(r"model replied in (\d+)s(?: via (\w[\w-]*))?", ln)
        if m:
            secs = int(m.group(1)); backend = m.group(2) or ""
            continue
        m = re.search(r"#(\d+) -> (done|pending|failed|review|blocked-needs-bigger-model|needs-review)", ln)
        if not m:
            continue
        jid, state = int(m.group(1)), m.group(2)
        row = c.execute("SELECT kind, size, milestone, attempts, title FROM jobs WHERE id=?", (jid,)).fetchone()
        if not row:
            continue
        done = state == "done"
        value = (1.0 if done else 0.0) + (0.5 if done and (row[0] in ("test", "test_vectors") or "test" in (row[4] or "").lower()) else 0.0)
        out.append({"id": jid, "kind": row[0], "size": row[1], "milestone": row[2], "backend": backend or "unknown",
                    "secs": secs or 0, "retries": row[3] or 0, "state": state, "success": done,
                    "tokens": 0, "value": value, "seeded": True})
        secs, backend = None, ""
    return out


def load_outcomes(c=None, days: int = 30) -> list:
    recs = []
    cutoff = time.time() - days * 86400
    if OUTCOMES.exists():
        for ln in OUTCOMES.read_text(errors="replace").splitlines():
            try:
                o = json.loads(ln)
            except Exception:
                continue
            if float(o.get("ts_epoch") or time.time()) >= cutoff:
                recs.append(o)
    if not recs and c is not None:
        recs = _seed_from_cycle_log(c)
    return recs


def fit(recs: list) -> dict:
    agg = {}
    for r in recs:
        cost = float(r.get("secs") or 0) / 60.0 + float(r.get("tokens") or 0) / 4000.0 + float(r.get("retries") or 0) * 0.5
        for d in DIMS:
            key = f"{d}:{r.get(d) or 'unknown'}"
            a = agg.setdefault(key, {"n": 0, "succ": 0, "cost": 0.0, "value": 0.0})
            a["n"] += 1
            a["succ"] += 1 if r.get("success") else 0
            a["cost"] += cost
            a["value"] += float(r.get("value") or 0)
    scores = {}
    for key, a in agg.items():
        n = a["n"]
        rate = (a["succ"] + 1) / (n + 2)          # Laplace smoothing
        cost = a["cost"] / n
        value = a["value"] / n
        score = rate * (1.0 + value) / (1.0 + cost)
        scores[key] = {"n": n, "success_rate": round(rate, 3), "cost": round(cost, 3),
                       "value": round(value, 3), "score": round(score, 4)}
    return scores


def load_scores() -> dict:
    try:
        return json.loads(SCORES.read_text()).get("scores") or {}
    except Exception:
        return {}


def job_score(scores: dict, kind=None, size=None, milestone=None, backend=None) -> float:
    vals = []
    for d, v in (("kind", kind), ("size", size), ("milestone", milestone), ("backend", backend)):
        if v is None:
            continue
        s = scores.get(f"{d}:{v}")
        vals.append(s["score"] if s else 0.5)
    return sum(vals) / len(vals) if vals else 0.5


def pick(cands: list, scores: dict, getter, rng=random):
    """Return (item, reason). Explore 10% of the time."""
    if not cands:
        return None, "empty"
    if len(cands) > 1 and rng.random() < EXPLORE:
        return rng.choice(cands), "explore"
    best = max(range(len(cands)), key=lambda i: (composite_score(scores, **getter(cands[i])), -i))
    return cands[best], "score"


def order(items: list, scores: dict, getter, rng=random) -> list:
    """Sort by score, then swap ~10% of positions at random for exploration."""
    ranked = sorted(items, key=lambda it: -composite_score(scores, **getter(it)))
    n = len(ranked)
    for i in range(n):
        if rng.random() < EXPLORE and n > 1:
            j = rng.randrange(n)
            ranked[i], ranked[j] = ranked[j], ranked[i]
    return ranked

# --- extra helpers appended/replaced on install ---
import math
from pathlib import Path as _P
import json as _json
import time as _time
import re as _re

RESEARCH_DIRS = [
    _P.home() / "cios" / "out" / "research",
    _P.home() / "cios" / "out" / "roadmap_proposals",
]
RESEARCH_FILES = [
    _P.home() / "cios" / "out" / "language_roadmap.md",
    _P.home() / "cios" / "out" / "ta_research.md",
    _P.home() / "cios" / "out" / "cios_os_roadmap.md",
]

_UNBLOCKS = None
_RESEARCH_CORPUS = None


def load_unblocks(c=None):
    global _UNBLOCKS
    if _UNBLOCKS is not None and c is None:
        return _UNBLOCKS
    counts = {}
    if c is None:
        try:
            import cq
            c = cq.db()
        except Exception:
            _UNBLOCKS = {}
            return _UNBLOCKS
    try:
        for row in c.execute("SELECT id, deps FROM jobs"):
            try:
                deps = _json.loads(row["deps"] or "[]")
            except Exception:
                deps = []
            for d in deps:
                try:
                    did = int(d)
                except Exception:
                    continue
                counts[did] = counts.get(did, 0) + 1
    except Exception:
        pass
    _UNBLOCKS = counts
    return counts


def _weekly_research_text() -> str:
    global _RESEARCH_CORPUS
    if _RESEARCH_CORPUS is not None:
        return _RESEARCH_CORPUS
    cutoff = _time.time() - 7 * 86400
    parts = []
    for folder in RESEARCH_DIRS:
        if not folder.exists():
            continue
        for p in folder.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".md", ".txt"} and p.stat().st_mtime >= cutoff:
                try:
                    parts.append(p.read_text(errors="replace")[:8000])
                except Exception:
                    pass
    for p in RESEARCH_FILES:
        if p.is_file():
            try:
                parts.append(p.read_text(errors="replace")[:8000])
            except Exception:
                pass
    _RESEARCH_CORPUS = "\n".join(parts).lower()
    return _RESEARCH_CORPUS


def research_relevance(title=None, milestone=None, kind=None) -> float:
    """0-1 boost from this week's research and roadmap_proposals."""
    corpus = _weekly_research_text()
    if not corpus:
        return 0.0
    score = 0.0
    terms = []
    if milestone:
        terms.append(str(milestone).lower())
    if kind:
        terms.append(str(kind).lower())
    if title:
        terms += [w.lower() for w in _re.findall(r"[A-Za-z][A-Za-z0-9_+-]{2,}", title)[:8]]
    hits = 0
    for t in terms:
        if t and t in corpus:
            hits += 1
    if terms:
        score = min(1.0, hits / max(3, len(terms) * 0.5))
    # slight volume bonus if the week produced research at all
    if corpus:
        score = min(1.0, score + 0.05)
    return score


def composite_score(scores: dict, kind=None, size=None, milestone=None, backend=None,
                    job_id=None, title=None, unblocks=None, research=None, id=None, **_kw) -> float:
    if job_id is None:
        job_id = id
    """Existing success/cost/value score, plus (a) jobs unblocked via deps and
    (b) weekly research/roadmap relevance. Fixed rules stay outside this function."""
    base = job_score(scores, kind=kind, size=size, milestone=milestone, backend=backend)
    if unblocks is None:
        unblocks = load_unblocks().get(int(job_id), 0) if job_id is not None else 0
    if research is None:
        research = research_relevance(title=title, milestone=milestone, kind=kind)
    return base * (1.0 + 0.25 * math.log1p(unblocks or 0)) * (1.0 + 0.20 * float(research or 0))

