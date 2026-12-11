#!/usr/bin/env python3
import json, sys
def main():
    with open('/root/cios/forexbot/out/carry-results-2026-12-11.json') as f:
        oracle = json.load(f)
    with open('/root/cios/forexbot/out/carry-2026-12-11.md') as f:
        harness = f.read()
    n = oracle['n']
    pf = oracle['pf']
    expr = oracle['expr']
    wins = oracle['windows']
    fin = oracle.get('financing', 0.0)
    net = expr - fin
    gate = (expr > 0 and pf >= 1.3 and wins >= 3)
    verdict = 'no-build' if not gate else 'PASS-flag'
    out = f"""## carry-sleeve-verdict-2026-12-11
n={n} pf={pf:.4f} expr={expr:.4f} wins={wins} financing={fin:.4f} net={net:.4f}
gate: {gate} verdict: {verdict}
"""
    with open('/root/cios/forexbot/out/carry-sleeve-verdict-2026-12-11.md', 'w') as f:
        f.write(out)
    print(out)
if __name__ == '__main__':
    main()
