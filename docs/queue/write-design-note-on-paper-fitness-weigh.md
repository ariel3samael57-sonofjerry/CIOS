# Write Design Note On Paper Fitness Weigh

<!-- drafted by the CIOS dev queue (job #7891, model tier large); merged on green CI, reported -->
## Design Note on Paper Fitness Weighting for Profit Factor

This note outlines a research slice for evolve tuning that centers profit factor as the primary weighting term in multi objective paper fitness. The approach uses cios-model with the specified fallback chain of gemini then groq then openrouter then local to generate and refine weighting parameters. All work remains confined to paper or testnet environments with no mainnet activity or live keys involved.

The weighting scheme multiplies base profit factor by a calibrated decay term derived from drawdown and turnover metrics. This produces a single scalar score that evolve can optimize without introducing external data sources. Acceptance requires the logic to reside in the target file rather than comments or stubs. Tests must demonstrate failure before the change and pass after it. Host gate verification plus full CI green status serve as final evidence.

The slice targets the paper fitness module to ensure consistent scoring across walk forward runs. Parameter updates occur only through documented evolve calls. Output stays within plain text limits and avoids any scaffolding that could mask incomplete implementation.
