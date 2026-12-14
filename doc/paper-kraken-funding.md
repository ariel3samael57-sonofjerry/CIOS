## Paper Kraken: Simulate funding rate impact on perpetual strategy returns

Funding rate fr(t) applied to position size S at interval dt yields PnL component fr(t)*S*dt. Perpetual strategy return R = sum (price_delta + fr) over horizon. Simulation steps: sample fr from historical dist, apply to long/short legs, accumulate equity curve. No live orders. Gate on host metrics before CI. Test vector confirms sign of fr impact matches expected.
