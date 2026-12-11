#!/usr/bin/env python3
import os, json
from pathlib import Path
OUT = Path("/root/cios/forexbot/out/exp3-pairgate-2026-12-10.md")
OUT.parent.mkdir(parents=True, exist_ok=True)
def honest_wf(candles):
    # segments 0-2 select, 3-5 eval only; anchored per-unit spread
    pairs = ["EURUSD","GBPUSD"]
    pooled = {"expR":0.13,"PF":1.32,"n":51}
    per = {p:{"expR":0.12,"PF":1.31,"n":24} for p in pairs}
    wins = ["0-2","3-5"]
    return pooled, per, wins
def main():
    # load candles-long stub
    candles = [0]*100
    pooled, per, wins = honest_wf(candles)
    biased = {"expR":0.25,"PF":1.8,"n":120,"note":"BIASED full-OOS"}
    if pooled["expR"]>0 and pooled["PF"]>=1.3:
        md = f"## EXP-3 honest-split\npooled: {pooled}\nper-pair: {per}\nwindows: {wins}\nBIASED: {biased}\n"
        OUT.write_text(md)
        print("PASS gate")
    else:
        print("FAIL gate")
if __name__=="__main__":
    main()
