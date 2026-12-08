# Paper krakenbot trailing-stop variants harness (job #4660)

Paper only. `krakenbot/trailing_stop_variants.py` replays cached Kraken 15m OHLC
(`~/cios/data/ohlc/*_15.csv`, read-only) and compares exit rules from the **same
entries**: a long every 24 bars (6 h) per pair, entry at the bar close, 0.26 % fee
per side, max hold 96 bars (24 h). Variants: no stop (hold 96), fixed trailing
1/2/4 %, ATR chandelier 2x/3x, and breakeven-then-trail.

Bar rules (no look-ahead): the stop in force during a bar was set from earlier bars;
an open below it fills at the open (gap), a low touching it fills at the stop, and
the bar's own high only lifts the stop for the next bar.

Run: `python3 -m krakenbot.trailing_stop_variants ~/cios/data/ohlc/*_15.csv --every 24`
Tests: `tests/krakenbot-trailing-stop-variants.sh` (10 tests).

## Result (2026-12-08, 93 pairs, 6188 trades per variant)

| variant | mean net return | win rate | avg hold (bars) | worst trade |
|---|---|---|---|---|
| hold 96 (no stop) | -0.481 % | 38.7 % | 93.1 | -85.0 % |
| fixed 1 % | -0.522 % | 21.2 % | 11.3 | -11.5 % |
| fixed 2 % | -0.591 % | 25.3 % | 24.1 | -11.5 % |
| fixed 4 % | -0.765 % | 30.0 % | 51.5 | -14.8 % |
| ATR 2x | -0.509 % | 22.3 % | 9.0 | -40.5 % |
| ATR 3x | -0.543 % | 23.5 % | 16.0 | -48.6 % |
| breakeven 2 % | -0.609 % | 18.6 % | 22.1 | -14.0 % |

Without EVAAUSD (a real 14 -> 0.42 collapse inside the window that supplies the
-85 % trades): hold -0.617 %, fixed 1 % -0.530 %, ATR 2x -0.520 %, ATR 3x -0.526 %.

## Reading it

- Entries are arbitrary on purpose, so nothing is positive: gross returns are about
  zero and the 0.52 % round-trip fee is the whole loss. A trailing stop does not
  create an edge; it trades win rate for tail protection.
- Stops cut the worst case a lot (-85 % -> -11.5 % for fixed 1-2 %) and cost
  about 0.04 % per trade on the full set, and *improve* the mean once the one
  collapsing asset is removed (hold -0.617 % vs fixed 1 % -0.530 %). Wider stops
  (4 %) had the worst mean and a deeper worst trade than 1-2 %.
- Caveat: the window is about 17 days of one market regime and pairs are highly
  correlated, so 6188 trades are far fewer independent samples than they look.
  Treat this as a harness demonstration. Re-run on longer history before changing
  any paper stop setting. Nothing here is wired into the bot.
