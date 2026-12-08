"""Regime-stratified walk-forward report (paper only)."""
import json
import sys

def regime_report(results):
    regimes = {}
    for r in results:
        reg = r.get("regime", "unknown")
        if reg not in regimes:
            regimes[reg] = {"trades": 0, "pnl": 0.0}
        regimes[reg]["trades"] += 1
        regimes[reg]["pnl"] += r.get("pnl", 0.0)
    return regimes

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "need results json"}))
        return
    with open(sys.argv[1]) as f:
        data = json.load(f)
    print(json.dumps(regime_report(data), indent=2))

if __name__ == "__main__":
    main()
