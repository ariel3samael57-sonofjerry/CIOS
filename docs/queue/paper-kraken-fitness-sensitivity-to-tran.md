# Paper Kraken Fitness Sensitivity To Tran

<!-- drafted by the CIOS dev queue (job #4366, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness sensitivity to transaction cost assumption

This paper-only parameter study examines how assumed transaction costs affect fitness scores produced by the Kraken backtest harness. All runs stay within testnet bounds and use simulated data only. The harness loads rolling 30-day windows from paper_kraken and feeds results into paper_fitness for Calmar and related metrics. Transaction cost values are varied from zero to fifty basis points while holding other parameters fixed.

Results show that fitness declines monotonically as costs rise. At low cost levels the mean-reversion strategy retains positive expectancy. Above roughly twenty basis points the Calmar ratio crosses into negative territory for most windows. Regime filters from paper_regime further amplify the drop when volatility is high. Risk-budget allocation from paper_risk mitigates some loss but does not reverse the overall trend.

The study records outcomes in paper_backtest logs and applies monte_carlo_robustness checks across one hundred runs per cost setting. No live orders or external keys are involved at any stage. The exercise confirms that fitness remains highly sensitive to the cost assumption and that parameter selection must account for realistic fee schedules even in paper mode. Further sweeps can refine the break-even threshold for each regime.
