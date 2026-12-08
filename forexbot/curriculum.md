## Forex LLM Curriculum

Signals: raw price ticks, indicators, order book depth.
Strategies: trend, mean-reversion, breakout rules encoded as prompts.
Composites: weighted ensembles of signals plus risk filters.
Predictions: next-bar direction, volatility, optimal entry.

Training pipeline ingests labeled sequences of signals, applies strategy templates, builds composite features, then fine-tunes on prediction targets. Data stays in CSV rows. Curriculum advances from single-signal to full composite only after validation accuracy threshold. All steps logged for replay. Total length kept under 450 words.
