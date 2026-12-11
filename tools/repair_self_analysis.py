#!/usr/bin/env python3
def aggregate_usd(paper_trades):
    usd_net = sum(t.get("usd_net", 0.0) for t in paper_trades)
    return usd_net
def per_pair_expectancy(paper_trades):
    by_pair = {}
    for t in paper_trades:
        p = t.get("pair")
        by_pair.setdefault(p, []).append(t.get("usd_net", 0.0))
    return {k: sum(v)/len(v) for k, v in by_pair.items()}
