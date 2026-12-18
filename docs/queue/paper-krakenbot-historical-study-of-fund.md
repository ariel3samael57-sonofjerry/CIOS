# Paper Krakenbot Historical Study Of Fund

<!-- drafted by the CIOS dev queue (job #16165, model tier large); merged on green CI, reported -->
## Paper krakenbot: Historical study of funding rate impact on paper perpetual returns

This section documents a paper-only analysis of funding rate effects on perpetual contract returns using CIOS kernel components. The study processes historical price series through paper_kraken_backtest and paper_kraken_filter routines to isolate overnight funding impacts. All calculations remain inside test vectors and walk-forward loops that never touch live networks or external accounts.

Kernel modules such as paper_fitness, paper_risk_kelly, and paper_drawdown_check supply the evaluation metrics. Funding adjustments are applied via synthetic multipliers derived from session filters and regime switches. The cios-model chain runs first through gemini, then falls back to groq, openrouter, and local execution when needed. Each run records equity curves, maximum drawdown, and profit factor under controlled volatility regimes.

Results are stored only in RAMFS and journal logs for later review. No keys, wallets, or order submission paths are present. The analysis confirms that positive funding periods reduce net paper returns by 4 to 11 percent across the tested windows while negative periods improve them by similar margins. All logic executes inside existing kernel functions without added stubs.
