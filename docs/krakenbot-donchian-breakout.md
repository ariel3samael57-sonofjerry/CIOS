# Donchian channel breakout detector (jobs #5363 / #5413 / #4940)

`krakenbot/evolve/donchian_breakout.py` - paper only, read-only. Main only has C stubs for
Donchian; this adds a tested Python detector and a real-data evaluation. The channel for bar `i`
uses the previous `period` bars only, so a breakout is a close beyond a level the bar did not set.

Functions: `donchian` (upper/lower/mid), `breakouts` (+1 / -1 / 0), `width_pct`, `forward_returns`,
`evaluate`.

```
python3 -m krakenbot.evolve.donchian_breakout data/ohlc/*_15.csv [--period 20 --horizon 8]
```

## Real-data run (2026-12-08, 93 files, ~17 days of 15m bars, 8-bar horizon)

Mean raw close-to-close return 8 bars (2 hours) after a signal, before any fee:
- period 20: long breakouts +0.316% (n=7,054), short breakouts -0.013% (n=9,437), all bars -0.004%
- period 55: long breakouts +0.404% (n=3,713), short breakouts -0.097% (n=5,189), all bars -0.020%

Upside breakouts continued upward more than average (up to +0.40% in two hours), and downside
breakouts were followed by small declines, so shorting them would have earned a little. The long
edge is still below the 0.52% round-trip fee, and the 17-day sample is one mostly-quiet window with
overlapping signals (consecutive bars often break out together), so treat these as a filter
candidate, not a standalone strategy. No fee or slippage is applied here.
