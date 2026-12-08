# Daily-loss-limit Monte-Carlo (job #5750)

`krakenbot/evolve/daily_loss_mc.py` - paper only, read-only on the krakenbot journal. Bootstraps real
`PAPER_EXIT` trade returns (pnl / entry notional of the matching `EXIT_SIGNAL`) into simulated days and stops
trading for the day once equity is `limit` below the day's open. Sizes `f` scale returns to a fraction of equity.
The live breaker is `paper_drawdown.py`; this is the offline stress test of how a cap changes outcomes.

```
python3 -m krakenbot.evolve.daily_loss_mc krakenbot/data/journal.jsonl [--fractions 0.5,1,2 --limits none,0.05,0.02]
```

## Real-data run (2026-12-08; 39 paired paper exits over 2.4 days, 16 trades/day, 30 simulated days, 2,000 paths)

The journal's mean trade return is -0.45% of notional, so every row decays; the useful signal is how much a cap limits the damage.
Median final equity (start 1.0) and ruin share (equity ever below 0.5):

- f 0.5: no cap 0.33 (ruin 95%); 5% cap 0.43 (80%); 2% cap 0.60 (8%)
- f 1.0: no cap 0.10 (ruin 99.9%); 5% cap 0.28 (96%); 2% cap 0.45 (71%)
- f 2.0: no cap 0.007 (100%); 5% cap 0.17 (99%); 2% cap 0.23 (97%)

A tighter daily cap helps materially when the trade expectancy is negative, because it cuts the number of
losing trades taken; it would cost upside with a positive-expectancy strategy. 39 trades over 2.4 days is a very small
sample with an iid assumption, so these are stress illustrations, not forecasts.
