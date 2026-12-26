"""One-off real-data social check, 2026-11-28. Run on the Ubuntu worker:
    python3 -u /root/cios/botlib/run_social_check.py
Writes /root/cios/botlib/out/social-check-2026-11-28.json
"""
import json
import time
from collections import Counter, defaultdict

from social import (CASHTAGS, aggregate_social_sentiment,
                    detect_sentiment_shift, fetch_all_social,
                    score_social_items)
from misinformation import detect_coordinated_campaign, filter_verified_sentiment

t0 = time.time()
items, failures = fetch_all_social(symbols=["BTC.X", "ETH.X", "SOL.X"],
                                   channels=["cointelegraph"],
                                   subreddits=[])
print("fetched %d items in %.1fs" % (len(items), time.time() - t0), flush=True)
print("failures: %s" % json.dumps(failures), flush=True)
scored = score_social_items(items)
for it in scored:
    if not it["asset"] and it.get("symbols"):
        it["asset"] = CASHTAGS.get(it["symbols"][0].split(".")[0])
        it["assets"] = [it["asset"]] if it["asset"] else []
by_asset = defaultdict(list)
for it in scored:
    by_asset[it["asset"] or "UNKNOWN"].append(it)
for asset, group in sorted(by_asset.items()):
    agg = aggregate_social_sentiment(group, asset, window=3600)
    mean = sum(s["score"] for s in group) / len(group)
    labels = Counter(s["label"] for s in group)
    shifts = detect_sentiment_shift(agg["series"], window=3,
                                    shift_threshold=0.3,
                                    volume_series=agg["volume"])
    print("ASSET %s n=%d mean=%.3f labels=%s trending=%s shifts=%s" % (
        asset, len(group), mean, dict(labels), agg["trending"][:5], shifts),
        flush=True)
camps = detect_coordinated_campaign(scored)
print("campaigns: %s" % json.dumps(camps), flush=True)
dropped = []
kept = filter_verified_sentiment(scored, dropped=dropped)
print("gate: kept %d / %d, dropped %d" % (len(kept), len(scored), len(dropped)),
      flush=True)
for it, reason in dropped[:10]:
    print("  DROPPED [%s] %s | %s" % (it["source"], reason,
                                      (it["text"] or "")[:100]), flush=True)
agree = tot = 0
for it in scored:
    ps = it.get("platform_sentiment")
    if ps in ("Bullish", "Bearish"):
        tot += 1
        if (ps == "Bullish") == (it["score"] > 0.08) or \
           (ps == "Bearish") == (it["score"] < -0.08):
            agree += 1
print("platform-sentiment agreement: %d/%d" % (agree, tot), flush=True)
out = {"ts": time.time(), "n_items": len(scored),
       "per_asset": {a: {"n": len(g),
                         "mean": round(sum(s["score"] for s in g) / len(g), 3),
                         "labels": dict(Counter(s["label"] for s in g))}
                    for a, g in by_asset.items()},
       "campaigns": camps, "kept": len(kept), "dropped": len(dropped),
       "failures": failures}
with open("/root/cios/botlib/out/social-check-2026-11-28.json", "w") as f:
    json.dump(out, f, indent=2)
print("saved out/social-check-2026-11-28.json", flush=True)
print("SAMPLE ITEMS:", flush=True)
for it in scored[:8]:
    print("  [%.2f %s %s] %s" % (it["score"], it["label"], it["source"],
                                 (it["text"] or "")[:120].replace("\n", " ")),
          flush=True)
