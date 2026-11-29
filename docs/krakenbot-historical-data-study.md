# Kraken paper bot: historical data study (queue #557)

Paper-only study of past paper trading outcomes, to identify fitness
improvements for the evolve loop. All figures are from the live Ubuntu
paper bot (`/root/cios/krakenbot`): `data/journal.jsonl`,
`data/paper_state.json`, and the `krakenbot-paper-stats.json` snapshot
taken 2026-11-28 18:54 ET. No live trading, no real money.

## Window and headline

- Window: 2026-11-16 13:14 ET to 2026-11-28 18:58 ET (~12.6 days),
  395,768 journal lines.
- Start cash $100,000.00; equity $99,981.93 (-$18.07, -0.018%);
  cash $99,365.28; fees $144.73; realized -$14.22; unrealized -$3.85.
- 336 trades, 99 wins (29.5% win rate); 335 exits; 1 open position
  (TRUMPUSD, entry $0.7595, mark $0.756, unrealized -$3.85).
- Fear & Greed 10 (Extreme Fear) at the snapshot time.

## Signal funnel

| event | count |
|---|---:|
| OPPORTUNITY_REJECTED | 365,965 |
| RISK_REJECTED | 20,761 |
| FILTER_REJECTED | 7,010 |
| SIGNAL / ORDER_INTENT / PAPER_FILL / PAPER_POSITION | 333 each |
| EXIT_SIGNAL / PAPER_EXIT | 335 |

333 signals from ~394k evaluated opportunities (0.08%): the funnel is
very selective. Risk gates reject 3x as often as the signal filter
(20,761 vs 7,010), so risk limits — not signal quality — are the
binding constraint. 71 distinct pairs were seen; 29 pairs filled.
Most-filled: XZECZUSD (38), VVVUSD (34), XXMRZUSD (27).

## Exit reasons (335 exits, total pnl -$14.12, exit-leg fees $73.28)

| reason | exits | pnl | fees |
|---|---:|---:|---:|
| trailing_stop | 224 | -11.90 | 3.74 |
| take_profit | 35 | +4.93 | 0.60 |
| stop_loss | 28 | -3.49 | 0.46 |
| profit_lock | 21 | +42.98 | 29.55 |
| trail_profit | 16 | +299.59 | 25.78 |
| catastrophic_stop | 5 | -228.89 | 6.54 |
| unarmed_stop | 3 | -117.11 | 6.55 |
| legacy_close | 3 | -0.21 | 0.05 |

(Exit pnl sums to -$14.12 vs realized -$14.22; the gap is rounding
and open-position timing.)

## Pair concentration

- Best: AKEUSD +$72.19, EVAAUSD +$59.48, PIEVERSEUSD +$58.07.
- Worst: XXMRZUSD -$108.36, XZECZUSD -$44.99, PORTALUSD -$40.47.
- The top 3 pairs made +$190 while one pair (XXMRZUSD) lost -$108:
  single-pair damage is the largest avoidable loss after tail stops.

## Backtest leaderboard (for contrast, not live results)

Incumbent genome c-a037656bc8: score -0.064, total -15.27, 47 trades,
win rate 82.98%, max drawdown 0.24%. Best entry c-c862167414:
score +0.013, total +61.28, 32 trades, win rate 90.63%, mdd 0.24%.
These win rates are backtest figures and are NOT comparable to the
live 29.5% — the gap itself is finding 3 below.

## Fitness improvements identified

1. **Price tail exits, not just equity drawdown.** Catastrophic-stop
   plus unarmed-stop exits: 8 exits, -$346.00 — 24x the net loss.
   `fitness()` already subtracts 20x max drawdown, but that is an
   equity-level term; it does not see per-trade tail events. Add a
   tail-loss term (worst-trade or 99th-percentile loss) or a separate
   tail-risk gate in the promotion check.
2. **Fix trailing-stop whipsaw.** Trailing stops are 67% of all exits
   and net -$11.90: the modal exit loses a little. The trail arms too
   early or too tight. By contrast `trail_profit` exits made +$299.59
   over 16 exits while `take_profit` made +$4.93 over 35 — winners are
   cut early and losers are trailed out. Arm the trail only after a
   profit threshold, and let fitness reward time-in-trade for winners.
3. **Close the live/backtest gap.** Live win rate 29.5% vs backtest
   genome win rates 77–91%. Backtest fitness cannot see this. Add a
   live-paper validation term: penalize genomes whose live win rate
   diverges from backtest, or require a minimum live sample before a
   genome can be promoted.
4. **Cap single-pair damage.** Per-pair fitness caps or pair-level
   drawdown limits would have contained XXMRZUSD (-$108.36) without
   touching the winners.
5. **Fee drag is the whole game at this size.** $144.73 in fees vs
   -$18.07 net equity change: fees are 8x the net result, and 236
   losing exits each pay fees. Fitness already nets taker fees in
   backtest, but any fitness change that raises trade count must clear
   the fee hurdle explicitly — score net-of-fees per trade, not gross.
