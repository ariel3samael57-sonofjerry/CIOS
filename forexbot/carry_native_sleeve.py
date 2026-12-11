#!/usr/bin/env python3
import json, os, sys
ORACLE = "/root/cios/forexbot/out/carry-native-results-2026-12-11.json"
HARNESS = "/root/cios/forexbot/out/carry-native-2026-12-11.md"
VERDICT = "/root/cios/forexbot/out/carry-native-sleeve-verdict-2026-12-11.md"
def main():
    with open(ORACLE) as f: o = json.load(f)
    p = o["carry_native_primary"]; n = p["oos"]; pf = p["PF"]; er = p["expR"]; wp = p["pos_windows"]
    fin = p.get("financing_total", 0.0); net = p.get("gross_price_total", 0.0); tw = p.get("trades_per_week", 0)
    with open(HARNESS) as f: h = f.read()
    if n != 26 or abs(pf - 1.300) > 0.01 or abs(er - 0.2444) > 0.01 or wp < 3:
        v = f"no-build: n={n} PF={pf:.4f} expR={er:.4f} windows={wp}/5 financing={fin} price_net={net} trades/week={tw}"
    else:
        v = f"PASS-flag: n={n} PF={pf:.4f} expR={er:.4f} (Adam go/no-go)"
    os.makedirs(os.path.dirname(VERDICT), exist_ok=True)
    with open(VERDICT, "w") as f: f.write(v + "\n")
    print(v)
if __name__ == "__main__": main()
