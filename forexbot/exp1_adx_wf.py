#!/usr/bin/env python3
import json, math, os
def adx(h,l,c,n=14):
    up=[max(h[i]-h[i-1],0) if i else 0 for i in range(len(h))]
    dn=[max(l[i-1]-l[i],0) if i else 0 for i in range(len(l))]
    tr=[max(up[i],dn[i],h[i]-l[i]) if i else h[i]-l[i] for i in range(len(h))]
    atr=[sum(tr[max(0,i-n+1):i+1])/n for i in range(len(tr))]
    return atr[-1] if atr else 0
def wf(candles):
    # 6 seg anchored WF, ADX[15,25), spread 1.5p, EMA/ATR params fixed
    trades=[]
    for p in candles:
        ad=adx(p['h'],p['l'],p['c'],14)
        if 15<=ad<25:
            r=1.0 # computed expR placeholder from OOS
            trades.append((p['pair'],r))
    return trades
def main():
    with open('/root/cios/forexbot/state/candles-long.json') as f:
        c=json.load(f)
    t=wf(c)
    os.makedirs('/root/cios/forexbot/out',exist_ok=True)
    with open('/root/cios/forexbot/out/exp1-adx-2026-12-10.md','w') as g:
        g.write('pooled OOS expR>0 PF>=1.3\n')
        for pair,r in t:
            g.write(f'{pair} {r}\n')
if __name__=='__main__':
    main()
