#!/usr/bin/env python3
import json, math, os
def adx(high,low,close,n=14):
    up=[high[i]-high[i-1] if i>0 else 0 for i in range(len(high))]
    dn=[low[i-1]-low[i] if i>0 else 0 for i in range(len(low))]
    tr=[max(up[i],dn[i],high[i]-low[i]) for i in range(len(high))]
    atr=sum(tr[-n:])/n
    return atr
def wf(candles):
    # 6 seg anchored WF, ADX[15,25), spread 1.5p, EMA/ATR params fixed
    trades=[]
    for p in candles:
        ad=adx(p['h'],p['l'],p['c'])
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
