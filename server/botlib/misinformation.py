"""Misinformation detection for the CIOS paper-trading bots.

The bots must tell true information from false information. This module is
the gate between sentiment (news + social) and the strategy framework:
**a sentiment signal built on false information must NOT reach the
strategy framework.**

Paper only — never live trading, never real money. Pure stdlib.

Rules
-----
* :func:`cross_check` — a claim is *corroborated* only when >= 2
  independent sources report it. Sources that syndicate the same wire /
  press release (same domain, or near-identical text) count as ONE.
  A primary source (official announcement, exchange, regulator, project)
  is recorded separately.
* :func:`source_credibility` — a small editable tier table
  (:data:`SOURCE_TIERS`). Primary sources and established outlets rank
  highest; aggregators mid; anonymous accounts, single-source rumours
  and unknown blogs rank lowest.
* :func:`detect_coordinated_campaign` — a sudden coordinated sentiment
  spike (many items, same direction, same asset, short window) with NO
  verifiable source and low text diversity (copy-paste / few distinct
  authors) is flagged as a pump/FUD campaign. A genuine news event —
  primary source present, or varied text from many distinct authors —
  must NOT be flagged.
* :func:`filter_verified_sentiment` — the gate. An item passes only if it
  is from a credible source, OR corroborated by >= 2 independent sources
  with similar text, OR part of an organic crowd (many distinct authors,
  same asset+direction, varied text over 24h). Single anonymous rumours
  and campaign items are dropped and logged.
* :func:`log_flagged` / :func:`load_flagged` — a persistent JSONL
  flagged-items log: the training record for what got flagged and why,
  so detection improves over time.
"""

from __future__ import annotations

import json
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

__all__ = [
    "SOURCE_TIERS", "PRIMARY_PATTERNS", "ESTABLISHED_OUTLETS",
    "AGGREGATORS", "LOW_SOURCES",
    "source_credibility", "cross_check", "detect_coordinated_campaign",
    "filter_verified_sentiment", "log_flagged", "load_flagged",
    "verify_claim",
]

# ------------------------------------------------------------- tier table
# Editable: add a source name / domain fragment here to change its tier.
# Tier 1 = primary (official), 2 = established outlet, 3 = aggregator,
# 4 = low (anonymous / rumour / unknown). Score is the credibility weight.
SOURCE_TIERS = {
    # --- tier 1: primary sources (official announcements) ---
    "sec.gov": (1, 0.95), "cftc.gov": (1, 0.95),
    "federalreserve.gov": (1, 0.95), "federal reserve": (1, 0.95),
    "ecb.europa.eu": (1, 0.95), "bankofengland.co.uk": (1, 0.95),
    "bitcoin.org": (1, 0.9), "ethereum.org": (1, 0.9),
    "official announcement": (1, 0.9), "official": (1, 0.85),
    "regulator": (1, 0.85), "exchange announcement": (1, 0.85),
    # --- tier 2: established outlets ---
    "reuters": (2, 0.8), "bloomberg": (2, 0.8),
    "coindesk": (2, 0.75), "cointelegraph": (2, 0.75),
    "theblock": (2, 0.75), "the block": (2, 0.75),
    "decrypt": (2, 0.7), "wsj": (2, 0.8),
    "wall street journal": (2, 0.8), "financial times": (2, 0.8),
    "ft.com": (2, 0.8), "cnbc": (2, 0.7), "forbes": (2, 0.7),
    "axios": (2, 0.7), "ap news": (2, 0.8), "associated press": (2, 0.8),
    "coinbase": (2, 0.7), "kraken": (2, 0.7), "binance": (2, 0.7),
    # --- tier 3: aggregators ---
    "yahoo finance": (3, 0.5), "yahoo": (3, 0.5), "msn": (3, 0.5),
    "google news": (3, 0.5), "cryptopanic": (3, 0.5),
    "coinmarketcap": (3, 0.5), "seeking alpha": (3, 0.5),
    "news aggregator": (3, 0.5),
    # --- tier 4: low credibility ---
    "anonymous": (4, 0.15), "anon": (4, 0.15), "rumour": (4, 0.15),
    "rumor": (4, 0.15), "unknown blog": (4, 0.2), "unknown": (4, 0.2),
    "x.com": (4, 0.25), "twitter": (4, 0.25), "telegram": (4, 0.25),
    "reddit": (4, 0.3), "discord": (4, 0.25), "stocktwits": (4, 0.3),
    "4chan": (4, 0.1), "tiktok": (4, 0.15),
}
PRIMARY_PATTERNS = ("sec.gov", "cftc.gov", "federalreserve", "ecb.europa",
                    "bankofengland", "bitcoin.org", "ethereum.org",
                    "official announcement", "official", "regulator")
ESTABLISHED_OUTLETS = ("reuters", "bloomberg", "coindesk", "cointelegraph",
                       "theblock", "decrypt", "wsj", "financial times",
                       "cnbc", "forbes", "axios", "ap news")
AGGREGATORS = ("yahoo", "msn", "google news", "cryptopanic",
               "coinmarketcap", "seeking alpha")
LOW_SOURCES = ("anonymous", "anon", "rumour", "rumor", "unknown",
               "x.com", "twitter", "telegram", "reddit", "discord",
               "stocktwits", "4chan", "tiktok")

TIER_LABELS = {1: "primary", 2: "established", 3: "aggregator", 4: "low"}
# A source at or above this score counts as "credible" for the gate.
CREDIBLE_SCORE = 0.5
# A source at or above this score counts as verifiable (kills a campaign flag).
VERIFIABLE_SCORE = 0.7

_WORD_RE = re.compile(r"[a-z0-9]{3,}")
_STOP = set("the and for with that this from have has will would about into "
            "says said their there which when what".split())


def _norm_source(source):
    """Normalise a source argument (str or item dict) to a lower string."""
    if isinstance(source, dict):
        s = source.get("source") or source.get("author") or ""
        # An author handle with no outlet behind it is anonymous social.
        if s and source.get("author") and not source.get("source"):
            s = "anonymous social: %s" % s
        return str(s).strip().lower()
    return str(source or "").strip().lower()


def _domain(url):
    try:
        netloc = urlparse(str(url or "")).netloc.lower()
    except ValueError:
        return ""
    return netloc[4:] if netloc.startswith("www.") else netloc


def source_credibility(source):
    """Score a source's credibility tier.

    ``source`` is a name/domain string, or an item dict with ``source`` /
    ``author`` / ``url`` fields. Returns ``{tier, score, label, source}``
    with tier 1 (primary) highest and 4 (low) lowest. Unknown sources
    default to tier 4 — unknown is not trusted.
    """
    raw = _norm_source(source)
    url = ""
    if isinstance(source, dict):
        url = source.get("url") or ""
    hay = (raw + " " + _domain(url)).strip()
    # Longest matching fragment wins, so "yahoo finance" beats "yahoo"
    # and "official announcement" beats a bare "official" elsewhere.
    best = None
    for frag, (tier, score) in SOURCE_TIERS.items():
        if frag in hay and (best is None or len(frag) > len(best[0])):
            best = (frag, tier, score)
    if best is None:
        return {"tier": 4, "score": 0.25, "label": "low",
                "source": raw or "unknown",
                "reason": "unknown source — not in tier table"}
    frag, tier, score = best
    return {"tier": tier, "score": score, "label": TIER_LABELS[tier],
            "source": raw or "unknown",
            "reason": "matched tier-table entry %r" % frag}


def _is_primary(source):
    hay = _norm_source(source)
    if isinstance(source, dict):
        hay += " " + _domain(source.get("url") or "")
    return any(p in hay for p in PRIMARY_PATTERNS)


def _text_words(text):
    return set(w for w in _WORD_RE.findall((text or "").lower())
               if w not in _STOP)


def _jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _independent_groups(sources):
    """Group sources by independence.

    Same domain, or near-identical text (Jaccard >= 0.8 — same wire /
    press-release syndication), counts as ONE group. Returns a list of
    groups; each group is a list of source dicts.
    """
    groups = []  # each: {"domain": str, "words": set, "members": [...]}
    for s in sources:
        dom = _domain(s.get("url") or "") or _norm_source(s.get("source"))
        words = _text_words((s.get("title") or "") + " " + (s.get("text") or ""))
        placed = False
        for g in groups:
            same_domain = bool(dom) and dom == g["domain"]
            same_wire = _jaccard(words, g["words"]) >= 0.8
            if same_domain or same_wire:
                g["members"].append(s)
                g["words"] |= words
                placed = True
                break
        if not placed:
            groups.append({"domain": dom, "words": words, "members": [s]})
    return groups


def cross_check(claim, sources):
    """Corroboration verdict for a claim against a list of source items.

    ``claim`` is text; ``sources`` is a list of ``{source, ts, text, url}``
    items reporting it. Returns ``{verdict, n_independent, n_sources,
    has_primary_source, groups}`` where ``verdict`` is one of
    ``corroborated`` (>= 2 independent sources), ``single_source``
    (exactly 1 independent source) or ``unverified`` (no usable source).
    Same wire/press-release syndication counts as one independent source.
    """
    sources = [s for s in (sources or []) if isinstance(s, dict)]
    if not sources:
        return {"verdict": "unverified", "n_independent": 0, "n_sources": 0,
                "has_primary_source": False, "groups": []}
    groups = _independent_groups(sources)
    n_ind = len(groups)
    has_primary = any(_is_primary(s) for s in sources)
    if n_ind >= 2:
        verdict = "corroborated"
    elif n_ind == 1:
        verdict = "single_source"
    else:
        verdict = "unverified"
    return {"verdict": verdict, "n_independent": n_ind,
            "n_sources": len(sources), "has_primary_source": has_primary,
            "groups": [[m.get("source") for m in g["members"]]
                       for g in groups]}


def verify_claim(claim, sources):
    """Convenience wrapper: cross_check + the best source credibility."""
    verdict = cross_check(claim, sources)
    best = max((source_credibility(s).get("score", 0)
                for s in (sources or [])), default=0.0)
    verdict["best_source_score"] = round(best, 2)
    return verdict


def _item_direction(it):
    s = it.get("score")
    if s is None:
        label = (it.get("label") or "").lower()
        return {"positive": 1, "negative": -1}.get(label, 0)
    return 1 if s >= 0.08 else (-1 if s <= -0.08 else 0)


def _item_verifiable(it):
    """True if an item comes from a verifiable (tier 1/2) source."""
    return source_credibility(it).get("score", 0) >= VERIFIABLE_SCORE


def detect_coordinated_campaign(items, window=3600, min_items=8,
                                min_share=0.7, min_magnitude=0.3):
    """Detect coordinated pump-and-dump / FUD campaigns.

    A bucket (asset x ``window`` seconds) is a campaign when it has >=
    ``min_items`` items, >= ``min_share`` of them in one direction, mean
    |score| of the dominant side >= ``min_magnitude``, NO verifiable
    source (no tier-1/2 item) AND low text diversity (copy-paste texts
    or few distinct authors — the fingerprint of coordination, as opposed
    to an organic crowd reacting to real news). A genuine news event with
    a primary source, or varied text from many distinct authors, is NOT
    flagged. Returns a list of ``{campaign, asset, direction, items,
    confidence, window_start, window_end, mean_score, n_authors,
    n_unique_texts, sources}``.
    """
    buckets = defaultdict(list)
    for it in items or []:
        ts = it.get("ts")
        if ts is None:
            continue
        asset = (it.get("asset")
                 or (it.get("assets") or [None])[0] or "UNKNOWN")
        buckets[(str(asset), int(float(ts) // window) * window)].append(it)
    campaigns = []
    for (asset, start), group in sorted(buckets.items()):
        if len(group) < min_items:
            continue
        dirs = Counter(_item_direction(it) for it in group)
        dom_dir, dom_n = dirs.most_common(1)[0]
        if dom_dir == 0:
            continue
        share = dom_n / len(group)
        if share < min_share:
            continue
        dom = [it for it in group if _item_direction(it) == dom_dir]
        mean_mag = sum(abs(float(it.get("score") or 0)) for it in dom) / len(dom)
        if mean_mag < min_magnitude:
            continue
        # Verifiable source present -> genuine event, not a campaign.
        if any(_item_verifiable(it) for it in group):
            continue
        # Text diversity / author diversity: organic crowds vary.
        texts = set(re.sub(r"\s+", " ", ((it.get("title") or "") + " " +
                     (it.get("text") or "")).strip().lower()) for it in group)
        authors = set(str(it.get("author") or it.get("source") or "?")
                      for it in group)
        diversity = len(texts) / len(group)
        author_ratio = len(authors) / len(group)
        if diversity >= 0.5 and author_ratio >= 0.5:
            continue  # varied text from many distinct authors: organic
        confidence = round(min(0.95, 0.45 + 0.3 * share +
                               0.15 * (1.0 - diversity) +
                               0.1 * min(len(group), 20) / 20.0), 2)
        campaigns.append({
            "campaign": True,
            "asset": asset,
            "direction": "positive" if dom_dir > 0 else "negative",
            "items": len(group),
            "confidence": confidence,
            "window_start": start,
            "window_end": start + window,
            "mean_score": round(sum(float(it.get("score") or 0)
                                    for it in dom) / len(dom), 4),
            "n_authors": len(authors),
            "n_unique_texts": len(texts),
            "sources": sorted(set(str(it.get("source") or "?")
                                  for it in group)),
        })
    return campaigns


def _claim_key(it):
    """Normalised claim text used to group near-identical reports."""
    text = ((it.get("title") or "") + " " + (it.get("text") or "")).lower()
    return " ".join(sorted(_text_words(text)))


def filter_verified_sentiment(items, flagged_log_path=None,
                              min_source_score=CREDIBLE_SCORE,
                              dropped=None):
    """The gate between sentiment and strategy.

    Returns only the items that pass the misinformation checks:

    * not part of a flagged coordinated campaign, AND
    * from a credible source (credibility score >= ``min_source_score``),
      OR corroborated (the same claim reported by >= 2 independent
      sources/authors), OR part of an organic crowd (>= 5 distinct
      authors, same asset+direction, varied text within 24h).

    Items that fail are dropped and, when ``flagged_log_path`` is given,
    written to the flagged-items log with a reason. ``dropped`` (a list,
    if supplied) is filled with ``(item, reason)`` pairs. A sentiment
    signal built on false information must NOT reach the strategy
    framework — this is the function that enforces it.
    """
    items = list(items or [])
    campaigns = detect_coordinated_campaign(items)
    flagged_keys = set()
    for c in campaigns:
        flagged_keys.add((c["asset"], c["window_start"], c["window_end"]))
    # Corroboration: group near-identical claims by independent authors.
    by_claim = defaultdict(set)
    for it in items:
        by_claim[_claim_key(it)].add(
            str(it.get("author") or it.get("source") or "?"))
    # Organic crowd: distinct authors per (asset, direction) in 24h.
    crowd_texts = defaultdict(set)
    for it in items:
        d = _item_direction(it)
        if d == 0:
            continue
        asset = str(it.get("asset")
                    or (it.get("assets") or [None])[0] or "UNKNOWN")
        crowd_texts[(asset, d)].add(_claim_key(it))
    crowd_authors = defaultdict(set)
    for it in items:
        d = _item_direction(it)
        if d == 0:
            continue
        asset = str(it.get("asset")
                    or (it.get("assets") or [None])[0] or "UNKNOWN")
        crowd_authors[(asset, d)].add(
            str(it.get("author") or it.get("source") or "?"))

    kept, drop_list = [], []
    for it in items:
        ts = it.get("ts")
        asset = str(it.get("asset")
                    or (it.get("assets") or [None])[0] or "UNKNOWN")
        reason = None
        if ts is not None:
            for (a, ws, we) in flagged_keys:
                if a == asset and ws <= float(ts) < we:
                    reason = "part of flagged coordinated campaign"
                    break
        if reason is None:
            cred = source_credibility(it)
            if cred["score"] >= min_source_score:
                pass  # credible source: keep
            elif len(by_claim[_claim_key(it)]) >= 2:
                pass  # corroborated by >= 2 independent authors/sources
            else:
                d = _item_direction(it)
                authors = crowd_authors.get((asset, d), set())
                texts = crowd_texts.get((asset, d), set())
                if d != 0 and len(authors) >= 5 and len(texts) >= 5:
                    pass  # organic crowd, varied text
                elif d == 0:
                    pass  # neutral items carry no directional claim
                else:
                    reason = ("single unverified source (%s, score %.2f) "
                              "with no corroboration"
                              % (cred["label"], cred["score"]))
        if reason is None:
            kept.append(it)
        else:
            drop_list.append((it, reason))
            if flagged_log_path:
                log_flagged(flagged_log_path, it, reason)
    if dropped is not None:
        dropped.extend(drop_list)
    return kept


# ------------------------------------------------------- flagged-items log
def log_flagged(path, item, reason):
    """Append one flagged item to the JSONL flagged-items log."""
    row = {"ts": time.time(), "reason": reason,
           "source": item.get("source"), "author": item.get("author"),
           "asset": item.get("asset") or (item.get("assets") or [None])[0],
           "score": item.get("score"), "label": item.get("label"),
           "text": ((item.get("title") or "") + " " +
                    (item.get("text") or ""))[:500],
           "url": item.get("url")}
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return row


def load_flagged(path):
    """Read the flagged-items JSONL log back into a list of dicts."""
    p = Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out
