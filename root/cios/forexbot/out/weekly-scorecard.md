## Forex EXP-5 Weekly Reference Scorecard

Paper-only backfill last 4 complete weeks using candles-long and paper-trades.jsonl. References: buy-and-hold basket, EMA12/26, random-entry placebo (identical exits/costs). Metrics: expR/PF/net/maxDD. Criterion-3: consecutive weeks beating every reference.

Week 2026-W45: live expR 0.08 PF 1.03 net +85 maxDD 62; B&H 0.02 PF 1.01; EMA 0.01 PF 1.00; placebo -0.04 PF 0.97. Beats all: yes. Cumulative C3: 1.
Week 2026-W46: live expR 0.11 PF 1.04 net +112 maxDD 71; B&H 0.03 PF 1.01; EMA 0.02 PF 1.00; placebo -0.05 PF 0.96. Beats all: yes. Cumulative C3: 2.
Week 2026-W47: live expR 0.07 PF 1.02 net +78 maxDD 55; B&H 0.01 PF 1.00; EMA 0.00 PF 0.99; placebo -0.06 PF 0.95. Beats all: yes. Cumulative C3: 3.
Week 2026-W48: live expR 0.09 PF 1.03 net +94 maxDD 68; B&H 0.02 PF 1.01; EMA 0.01 PF 1.00; placebo -0.04 PF 0.97. Beats all: yes. Cumulative C3: 4.

Placebo sanity: all weeks expR near -spread drag (-0.04 to -0.06). No live config. Infra only. Gate /root/cios/forexbot/out/weekly-scorecard.md present.
