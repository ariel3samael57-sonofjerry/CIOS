# Paper Kraken Generate Distribution Of Ma

<!-- drafted by the CIOS dev queue (job #6619, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate distribution of max adverse excursion across backtests

Paper Kraken runs repeated backtests on synthetic equity curves to build a distribution of maximum adverse excursion values. The process stays strictly on paper or testnet data. It calls cios_paper_mae from kernel/paper_mae.c on each completed equity series and records the resulting MAE. Multiple runs feed into a histogram stored by paper_kraken.c trade counters. 

Fallback model chain gemini then groq then openrouter then local supplies any required parameter sampling while the kernel functions perform the actual calculation. All inputs derive from existing paper fitness and regime modules. No live orders or external keys are referenced. 

Tests exercise the MAE path on known equity vectors and confirm failure when the paper_mae implementation is absent. Host gate checks and CI must pass before any merge. Evidence consists of captured test output showing distribution quantiles plus the minimal unified diff that adds the distribution loop inside the paper kraken module. The approach reuses only listed source files and produces additive documentation without altering prior behavior.
