# Historical study: 2026-Q3 funding rates and paper position sizing

<!-- job #2572. Paper only: public funding data + paper journal (read-only). -->

**Question.** The krakenbot paper bot trades spot, so it pays no
funding. If its positions had been perpetual longs (PF_XBTUSD-style),
how much would Q3 2026 funding have cost, and should funding change
position sizing?

**Data.**
- Kraken Futures public hourly `relativeFundingRate` for `PF_XBTUSD`,
  Jul 1 – Sep 30 2026: 2,208 hours.
- Paper journal hold times: 465 closed paper trades
  (PAPER_POSITION → PAPER_EXIT), Nov 16 – Dec 6 2026, from the rotated
  file `data/journal-20261206T075321Z.jsonl`. The bot rotated its journal
  at 100 MB on Dec 6 02:53 ET.
- Fee baseline: 0.52 % round trip (2 × 0.26 %, the paper journal's
  median fee/notional).
- Reproduce: `python3 research/studies/funding_carry.py funding.json --start 2026-07-01 --end 2026-10-01 --journal <journal>`
  and `research/studies/funding_skew.py` for the distribution.

## Q3 funding

| Statistic | Q3 2026 |
|---|---|
| Mean | +6.41e-6 / h (≈ +5.6 % annualised) |
| Median | +5.86e-6 / h |
| Skewness | +0.80 (spikes were positive: longs paying more) |
| Hours where longs paid | 77.8 % |
| Longest + / − streak | 87 h / 16 h |
| Min / Max | −2.91e-5 / +6.26e-5 |
| BTC spot | 59,959.4 → 83,564.7 (+39 %) |

This was a rally quarter with steady, modest positive funding. The
pattern is consistent across months:

| Month | Carry for a 1× long held all month |
|---|---|
| Jul | 0.47 % |
| Aug | 0.45 % |
| Sep | 0.49 % |
| **Quarter** | **1.42 %** |

Worst 24 h window: 0.093 % of notional. Worst 72 h: 0.20 %. The best
windows paid longs at most 0.016 %.

## Carry per paper trade

| Hold | Hours | Expected carry | Carry as share of fees |
|---|---|---|---|
| Median paper hold | 0.79 | 0.0005 % | 0.1 % |
| p90 paper hold | 4.43 | 0.0028 % | 0.5 % |
| 1 day | 24 | 0.015 % | 3 % |
| 3 days | 72 | 0.046 % | 9 % |

Q4 to date for comparison: 1.67 % carry over 67 days, worst 72 h
0.14 %. Funding was higher, but the same order of magnitude.

## Reading

1. **Funding barely matters at the paper bot's holding times.** The
   median paper trade lasts about 47 minutes. Even the worst 24 h
   funding window (0.09 %) is under a fifth of the 0.52 % round-trip
   fee, and typical carry per trade is a rounding error.
2. **Fees are the real cost.** Holding under 1 h means fees have to be
   covered by moves that are typically about 0.5 % (see job #2551's
   slippage study). That, not funding, is the constraint on sizing and
   holding time.
3. **Funding only starts to matter for multi-day holds.** A 3-day perp
   long costs about 9 % of fees at Q3 rates and up to about 0.2 % of
   notional in a bad window.

## Position-sizing implications (paper research only)

- Don't size on funding for the current paper strategies. A funding
  term would add complexity without changing outcomes.
- If a future paper variant uses perps with holds of 24 h or more,
  deduct expected carry (mean hourly × hold hours) from the edge in the
  fitness function. Cap size when trailing 72 h funding is above
  0.15 % (the top of Q3/Q4 observations).
- The more useful lever is **holding time**. The median 0.79 h hold is
  in the cost-dominated range. Lengthening holds (wider trail, job #909)
  and filtering low-ATR entries (job #2536) do more for net results than
  any funding rule.

## Limitations

- The paper hold times are from Nov–Dec, not Q3. The bot didn't record
  Q3 paper trades in this journal.
- Carry is computed against BTC funding for all positions. Altcoin perps
  often have higher and more volatile funding.
- Perp basis and mark-price effects are ignored. This is descriptive
  only.
