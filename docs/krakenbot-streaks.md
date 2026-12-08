# Paper krakenbot losing-streak study (job #5090)

Paper only. Read-only on the paper journal; no live path touched.

Run: `python3 -m krakenbot.streaks krakenbot/data/journal.jsonl`

Counts the runs of consecutive losing trades (`PAPER_EXIT` with pnl < 0, in time
order), then asks how unusual the longest run is: it simulates 20,000 sequences of
the same length where every trade loses independently at the observed loss rate
(seeded, so the number is reproducible).

## Result (2026-12-08): 34 paper exits, 2026-12-06 03:55 to 2026-12-08 09:47 ET

- Losses 12 of 34 (35.3 %). Loss streaks: 4 (lengths 1, 2, 3 and 6; mean 3.0).
- Longest streak 6. Chance of a run of 6 or more in 34 iid trades at that loss rate:
  3.8 %.
- All 6 trades in the longest streak were `unarmed_stop` exits, between 2026-12-06
  15:47 and 2026-12-07 09:17 ET. Of the 12 losses, 11 were `unarmed_stop` and 1 was
  `unarmed_time_stop`; all 22 winners were `trail_profit` (14) or `profit_lock` (8).

## Reading it

- The long streak is somewhat more clustered than chance (3.8 %), and it is one
  stop-out type in one stretch of time, which fits a market-wide move hitting several
  open positions rather than independent bad luck.
- Caveats: only 34 trades over about 2 days, so one streak decides the result; a 3.8 %
  tail on a single observation is a hint, not evidence. The iid null ignores that
  trades overlap in time. pnl is the journal's `pnl` field as recorded.
- Use: a streak-based pause (the bot's `streak` / `streak_pause` filter settings)
  should be judged on a longer paper history before its parameters are tuned to this.
