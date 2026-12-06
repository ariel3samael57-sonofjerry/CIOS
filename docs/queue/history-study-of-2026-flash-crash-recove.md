# History study: 2026 flash-crash recovery times (archival test data)

<!-- job #2434. Pure archival analysis of stored/public OHLC. No execution, paper only. -->

**Question.** When a coin drops sharply within a few hours, how deep is
the drop, and how long does it take to win back half of the drop, and
all of it? Large caps and small caps are compared.

**Definition** (`research/studies/flash_crash_recovery.py`):
- **Flash crash:** the low is at least *D* below the highest high of the
  previous *L* bars, and the low comes within *W* bars of that high.
- **Recovery:** counted from the crash low until a *close* regains half
  the drop ("half") and the whole drop ("full").
- **Censored:** the data ends before a full recovery.
- **Cooldown:** a pair gets no new event until its last one has fully
  recovered, or after a 24 h cooldown.

**Data (no fetch-and-trade; stored or public OHLC only):**

| Set | Bars | Pairs | Window (UTC) | Params |
|---|---|---|---|---|
| A: krakenbot offload cache `data/ohlc/*_15.csv` | 15 min | 27 | Nov 9 – Nov 27 2026 | D = 6 %, W = L = 16 bars (4 h) |
| B: Kraken public OHLC, majors | 1 h | BTC, ETH, SOL, XRP | Nov 6 – Dec 6 2026 | D = 4 %, W = L = 4 bars (4 h) |

Reproduce: `python3 research/studies/flash_crash_recovery.py --drop 0.06 data/ohlc/*_15.csv`
and `... --drop 0.04 --window 4 --lookback 4 --cooldown 24 --bar-minutes 60 *_60.csv`.

## Results

### Set A: 27 pairs, 15-minute bars, drops ≥ 6 % within 4 h

| Group | Events | Median depth | Half recovered | Median to half | Full recovered | Median to full | Censored |
|---|---|---|---|---|---|---|---|
| All | 101 | 7.1 % | 76 | 5.4 h | 57 | 20.3 h | 44 |
| Large caps (BTC, ETH, SOL, XRP, LTC, LINK, ADA, DOGE, PAXG) | 16 | 6.4 % | 12 | 6.3 h | 9 | 66.8 h | 7 |
| Small/mid caps (the other 18) | 85 | 7.4 % | 64 | 4.6 h | 48 | 14.1 h | 37 |

- Most events were in thin small caps: AKE (16), ZEC (10), PEARL (7) and
  VVV (7). The deepest were PEARL −54 % and ASTER −33 %, and neither had
  recovered by the end of the data.
- The longest half and full recoveries were 214 h and 300 h.

### Set B: BTC/ETH/SOL/XRP, 1-hour bars, drops ≥ 4 % within 4 h

| Events | Median depth | Half recovered | Median to half | Full recovered | Median to full | Censored |
|---|---|---|---|---|---|---|
| 42 (BTC 8, ETH 12, SOL 12, XRP 10) | 5.1 % | 27 | 4.0 h | 10 | 67.5 h | 32 |

The events cluster on market-wide flushes, where several majors share
the same low hour (times in ET):

| Low (ET) | Pairs | Depth | Recovery |
|---|---|---|---|
| Fri Nov 20, 10 AM–1 PM | ETH, SOL, XRP, BTC | 5.5–8.6 % | all recovered fully in ~67–70 h |
| Mon Nov 23, 12–1 PM | XRP, SOL, ETH, BTC | 5.1–7.7 % | none recovered even half |
| Thu Dec 3, 12–1 AM | ETH, BTC, SOL, XRP | 4.3–6.2 % | not fully recovered by Dec 6 |
| Sat Dec 5, 5–10 AM | BTC, XRP, SOL, ETH | 4.1–8.3 % | half back within 1–17 h; SOL fully in 9 h, BTC/XRP/ETH not by Dec 6 |

## Reading

1. **Half recoveries are quick; full recoveries often don't happen.**
   In both sets the median time to win back half the drop is about
   4–6 hours. Most large-cap events never fully recovered inside the
   window: 32 of 42 in set B. That fits the backdrop: BTC fell from
   about 75.5k (Nov 6) to about 43.8k (Dec 6).
2. **Small caps bounce faster, but some never come back.** The median
   full recovery is 14 h versus 67 h for large caps, yet the deepest
   small-cap crashes (−33 % to −54 %) stayed unrecovered.
3. **Crashes are market-wide events.** In set B the four majors usually
   bottomed in the same hour. Treating them as separate dip-buy chances
   just stacks one bet.

## Implications for the paper bot (paper research only)

- **Dip-buy rule.** Expecting a reversion to the pre-crash high in a
  falling market loses money. A paper target of about half the drop,
  with a time stop, fits these numbers better than a full-retrace target.
- **Exposure.** Cap total exposure during market-wide flushes, since
  majors move together. One crash means one position.
- **Small caps.** Treat crashes over 20 % as possible regime breaks
  (exit or skip), not dips.

These are hypotheses for the paper evolve and backtest pipeline, not
changes to the live bot.

## Limitations

- About 3–4 weeks of data in one strongly bearish stretch. Recovery
  times in a range-bound or rising market will differ.
- Closes are used for recovery. Wicks can recover sooner.
- Censoring hides the slowest recoveries, so the medians above
  understate the true recovery times.
- The thresholds (6 % and 4 % in 4 h) are choices. The script takes
  other values.
