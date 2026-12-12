#!/usr/bin/env python3
import json, os, sys
ORACLE = "forexbot/out/carry-native-results-2026-12-11.json"
HARNESS = "forexbot/out/carry-native-2026-12-11.md"
VERDICT = "forexbot/out/carry-native-sleeve-verdict-2026-12-11.md"
def main():
    oracle_path = sys.argv[1] if len(sys.argv) > 1 else ORACLE
    harness_path = sys.argv[2] if len(sys.argv) > 2 else HARNESS
    with open(oracle_path) as f: o = json.load(f)
    p = o["carry_native_primary"]["oos"]; n = p["n"]; pf = p["PF"]; er = p["expR"]; wp = p["pos_windows"]
    fin = p.get("financing_total", 0.0); net = p.get("gross_price_total", 0.0); tw = p.get("trades_per_week", 0)
    with open(harness_path) as f: h = f.read()
    if n != 26 or abs(pf - 1.300) > 0.01 or abs(er - 0.2444) > 0.01 or wp < 3:
        v = f"no-build: n={n} PF={pf:.4f} expR={er:.4f} windows={wp}/5 financing={fin} price_net={net} trades/week={tw}\nno sleeve code may trade paper"
    else:
        v = f"PASS-flag: n={n} PF={pf:.4f} expR={er:.4f} (Adam go/no-go)\nsleeve go/no-go is Adams decision"
    os.makedirs(os.path.dirname(VERDICT), exist_ok=True)
    with open(VERDICT, "w") as f: f.write(v + "\n")
    print(v)
if __name__ == "__main__": main()
