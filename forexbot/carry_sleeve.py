#!/usr/bin/env python3
import json, sys
def main():
    op = sys.argv[1] if len(sys.argv)>1 else 'forexbot/out/carry-results-2026-12-11.json'
    hp = sys.argv[2] if len(sys.argv)>2 else 'forexbot/out/carry-2026-12-11.md'
    with open(op) as f:
        oracle = json.load(f)
    o = oracle['carry_primary']['oos']
    n, pf, expr, wins, fin = o['n'], o['PF'], o['expR'], oracle['pos_windows'], oracle['financing_total']
    gate = (expr > 0 and pf >= 1.3 and wins >= 3)
    if not gate:
        out = "## carry-sleeve-verdict-2026-12-11\nno-build: no sleeve code may trade paper\n"
    else:
        out = "## carry-sleeve-verdict-2026-12-11\nPASS-flag: sleeve go/no-go is Adams decision (never build trading code in this job)\n"
    with open('forexbot/out/carry-sleeve-verdict-2026-12-11.md', 'w') as f:
        f.write(out)
    print(out)
if __name__ == '__main__':
    main()
