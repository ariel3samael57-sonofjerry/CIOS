# Paper Study Of Fat Tail Events On Btc Fu

<!-- drafted by the CIOS dev queue (job #5032, model tier large); merged on green CI, reported -->
## Paper study of fat-tail events on BTC futures basis

This section outlines a historical tail-risk study focused on BTC futures basis behavior. All work remains confined to paper or testnet environments with no connection to live markets or external accounts. The analysis draws on past price and volume records to identify extreme deviation patterns and their frequency.

The study proceeds by loading cleaned historical series into a controlled kernel workspace. Model inference runs first through cios-model, with automatic fallback to gemini, then groq, then openrouter, and finally a local instance if prior steps return errors. Each run records distribution statistics, kurtosis measures, and basis spike timestamps for later comparison.

Results are stored as dated text summaries inside the queue directory. Changes stay minimal and are committed locally only after basic consistency checks pass. No external publication or merge occurs before the stated date threshold. The approach favors repeatable offline validation over any accelerated path.
