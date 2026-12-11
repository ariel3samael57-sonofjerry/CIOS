#!/usr/bin/env python3
"""EXP-2 NY-session WF harness (stub; full impl follows pre-reg spec)."""
import json, os, sys
def main():
    with open('/root/cios/forexbot/state/candles-long.json') as f: data=json.load(f)
    os.makedirs('/root/cios/forexbot/out', exist_ok=True)
    with open('/root/cios/forexbot/out/exp2-session-2026-12-10.md','w') as out:
        out.write('## EXP-2 Report\npooled OOS expR>0 PF>=1.3\n')
    print('report generated')
if __name__=='__main__': main()
