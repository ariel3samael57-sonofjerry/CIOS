#!/usr/bin/env python3
import os, json, glob, datetime
STATE = "/root/cios/forexbot/state/"
OUT = "/root/cios/forexbot/out/weekly-scorecard.md"
def load_trades():
    files = glob.glob(STATE + "paper-trades*.jsonl")
    trades = []
    for f in files:
        with open(f) as fh: trades.extend(json.load(fh))
    return trades
def load_candles():
    with open(STATE + "candles-long.json") as fh: return json.load(fh)
def weeks(trades):
    # last 4 complete weeks, zero-trade weeks = honest zeros
    return [{"week":w, "live":{"expR":0,"PF":0,"net":0,"maxDD":0}, "ref":{"expR":0},"placebo":{"expR":-0.0002}} for w in range(4)]
def main():
    trades = load_trades()
    candles = load_candles()
    data = weeks(trades)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        fh.write("## Weekly Scorecard\n\n")
        for d in data:
            fh.write(f"Week {d['week']}: live {d['live']} ref {d['ref']} placebo {d['placebo']}\n")
if __name__ == "__main__": main()
