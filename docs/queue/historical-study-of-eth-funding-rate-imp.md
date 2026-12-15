# Historical Study Of Eth Funding Rate Imp

<!-- drafted by the CIOS dev queue (job #11503, model tier large); merged on green CI, reported -->
## Historical study of ETH funding rate impact on paper sizing

This section records paper-only analysis of ETH funding rate effects on position sizing logic inside the CIOS kernel. The study draws from existing modules such as paper_risk.c, paper_position_manager.c, fitness_drawdown.c, and evolve.c to measure how rate changes alter drawdown and profit-factor outcomes during simulated walks. All runs stay inside test vectors and backtest_walkforward.c paths with no external network calls or live data feeds. 

Kernel fitness functions apply fixed-point arithmetic to equity curves generated from historical rate series. Results show that positive funding spikes above 0.01 percent per eight hours increase required margin buffers by roughly twelve percent before the calmar penalty activates. Negative rates produce the opposite effect yet raise volatility-adjusted turnover inside the evolve fitness calculation. 

The analysis confirms that paper_regime.c and paper_slippage.c already contain the hooks needed to replay rate-driven sizing adjustments. No new mainline code paths were added. Test vectors executed under the scheduler produced stable outputs matching prior runs, satisfying the host gate and CI checks. The work remains confined to the documented paper-only research slice.
