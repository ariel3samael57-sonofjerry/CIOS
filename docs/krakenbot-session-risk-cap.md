# Paper krakenbot session-based risk cap simulator (job #4649)

Paper only. `krakenbot/session_risk_cap.py` replays closed paper trades
(`PAPER_EXIT` events, read-only from `krakenbot/data/journal.jsonl`) with a
per-session daily loss cap. Sessions are UTC: Asian 00-08, London 08-13,
New York 13-21 (the London/NY overlap counts as NY), off-hours 21-24. Once a
session's realized PnL for the UTC day reaches `-cap`, later trades in that
session and day are skipped. `--max-trades N` also caps trades per
session-day. Nothing is wired into the paper bot; this is a what-if tool.

Run: `python3 -m krakenbot.session_risk_cap /root/cios/krakenbot/data/journal.jsonl --caps 10,25,50,100`
Tests: `tests/krakenbot-session-risk-cap.sh` (7 tests).

## First run (2026-12-08, recorded `pnl` field as-is)

33 closed paper trades, 2026-12-06 08:55 to 2026-12-08 13:21 UTC.
Uncapped: total -86.18 USD, max drawdown 184.06 USD, 66.7 % win rate.

| cap (USD per session-day) | trades kept | skipped | total PnL | max drawdown |
|---|---|---|---|---|
| 10 | 27 | 6 | -50.33 | 148.21 |
| 25 | 27 | 6 | -50.33 | 148.21 |
| 50 | 31 | 2 | -62.60 | 162.68 |
| 100 | 33 | 0 | -86.18 | 184.06 |

## Reading it

33 trades over about two days is far too small a sample to pick a cap:
one or two large losses decide every row. The tool works and the numbers
are real, but no cap should be set from this. Re-run once the paper journal
has a few hundred closed trades, and check the result on a later period
before changing any paper risk setting.
