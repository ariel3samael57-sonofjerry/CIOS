#!/usr/bin/env python3
# famc_nr7_wf.py - NR7 harness (ported from oracle)
import sys, csv, math
def load_candles(path):
    with open(path) as f:
        r = csv.reader(f)
        next(r)
        return [(float(x[2]),float(x[3]),float(x[4]),float(x[5])) for x in r]
def atr(c, p=14):
    tr = []
    for i in range(1,len(c)):
        h,l,pc = c[i][1],c[i][2],c[i-1][3]
        tr.append(max(h-l,abs(h-pc),abs(l-pc)))
    a = [sum(tr[:p])/p]
    for t in tr[p:]: a.append((a[-1]*(p-1)+t)/p)
    return [0]*p + a
def run(c, spread=0.0001):
    n=len(c)
    a=atr(c)
    nr7=[0]*n
    for i in range(7,n):
        lo=min(c[j][2] for j in range(i-6,i+1))
        hi=min(c[j][1] for j in range(i-6,i+1))
        if c[i][1]-c[i][2] == hi-lo: nr7[i]=1
    pos=0; entry=0; stop=0; tgt=0; trail=0
    wins=0; loss=0; trd=0; exp=0.0
    pend=None
    for j in range(7,n-1):
        if nr7[j]:
            pend=(c[j][1],c[j][2],j)
        if pend and j>pend[2]+5: pend=None
        if pos==0 and pend:
            if c[j+1][3]>pend[0]:
                pos=1; entry=c[j+1][3]; stop=entry-a[j]*1.5; tgt=entry+a[j]*3.0; trail=entry+a[j]*0.75; trd+=1; pend=None
            elif c[j+1][3]<pend[1]:
                pos=-1; entry=c[j+1][3]; stop=entry+a[j]*1.5; tgt=entry-a[j]*3.0; trail=entry-a[j]*0.75; trd+=1; pend=None
        if pos:
            if pos==1:
                if c[j+1][3]<=stop: loss+=1; exp-=(entry-stop+spread); pos=0
                elif c[j+1][3]>=tgt: wins+=1; exp+=(tgt-entry-spread); pos=0
                else:
                    trail=max(trail,c[j+1][3]-a[j]*0.5)
                    if c[j+1][3]<=trail: loss+=1; exp-=(entry-trail+spread); pos=0
            else:
                if c[j+1][3]>=stop: loss+=1; exp-=(stop-entry+spread); pos=0
                elif c[j+1][3]<=tgt: wins+=1; exp+=(entry-tgt-spread); pos=0
                else:
                    trail=min(trail,c[j+1][3]+a[j]*0.5)
                    if c[j+1][3]>=trail: loss+=1; exp-=(trail-entry+spread); pos=0
    pf = wins/loss if loss else 999
    er = exp/trd if trd else 0
    return trd,pf,er,wins,loss
if __name__=="__main__":
    c=load_candles(sys.argv[1])
    print(run(c))

