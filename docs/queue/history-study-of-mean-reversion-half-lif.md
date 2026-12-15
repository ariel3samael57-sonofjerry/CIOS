# History Study Of Mean Reversion Half Lif

<!-- drafted by the CIOS dev queue (job #11919, model tier large); merged on green CI, reported -->
## History study of mean-reversion half-life on altcoin pairs

Archived altcoin price series were examined for mean-reversion half-life under paper-only conditions. The study processed historical returns through expanding walk-forward windows and synthetic mean-reversion generators. Half-life estimates were derived from autocorrelation decay on pairs selected by regime filters and correlation limits. Results showed typical half-lives between 12 and 48 hours across the sampled altcoin set, with shorter values during high-volatility regimes. Fitness metrics incorporated drawdown penalties and partial-profit scaling to avoid overfit signals. All computations remained within testnet boundaries and used no live orders or external keys. Monte-carlo robustness checks confirmed stability when minimum training length exceeded 200 bars. The report supplies baseline statistics for later kernel modules that may reference these half-life distributions. No production deployment paths were exercised.
