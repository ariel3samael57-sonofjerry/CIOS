# Paper krakenbot R-multiple distribution (job #5345)

Paper only. Read-only on the paper journal; no live path touched.

Run: `python3 -m krakenbot.r_multiple krakenbot/data/journal.jsonl`

Each `PAPER_EXIT` is matched to the earlier `PAPER_POSITION` of the same pair. The
risk unit is one ATR at entry in cash, `R = atr_value * qty` (both from the journal),
and a trade's R-multiple is the journal `pnl` divided by R. One ATR is a stated
convention, not the bot's actual stop distance. Exits with no earlier position in the
journal are reported as `unmatched` and left out.

## Result (2026-12-08): 31 matched paper trades (3 unmatched), 2026-12-06 to 2026-12-08

| metric | value |
|---|---|
| win rate | 64.5 % |
| average win | +1.06 R |
| average loss | -3.14 R |
| expectancy | -0.43 R per trade |
| median | +0.57 R |
| 10th / 90th percentile | -3.51 R / +1.48 R |
| worst / best | -4.14 R / +4.64 R |

Histogram (bin lower edge, 0.5 R wide): -4.5: 1, -4.0: 3, -3.5: 3, -3.0: 1, -2.5: 2,
-1.5: 1, 0.0: 3, 0.5: 10, 1.0: 4, 1.5: 1, 2.5: 1, 4.5: 1.

## Reading it

- The shape is the usual trade-off in reverse: most trades win a little (median +0.57 R)
  while a minority lose 2.5 to 4 ATR, enough to pull expectancy negative (-0.43 R) even at a
  64.5 % win rate.
- The losing exits are about 3 ATR on average (the R unit only measures them in ATR; it does not
  say what the stop distance was meant to be).
- Caveats: 31 trades over about 2 days; the ATR unit is a convention; pnl is as recorded in
  the journal; 3 exits had no matching entry. Treat it as a tracker baseline, not a verdict.
