# Paper Study Of Weekend Effect Decay On A

<!-- drafted by the CIOS dev queue (job #13648, model tier large); merged on green CI, reported -->
## Paper study of weekend effect decay on altcoin pairs

Historical data analysis of weekend effect decay examines altcoin pair returns from prior sessions only. The study runs under paper constraints with cios-model invoked first, then falling back through gemini, groq, openrouter, and local execution. Input series come from existing kernel modules such as paper_backtest and walkforward. Logic computes decay rates by comparing Friday close to Monday open performance across multiple regimes while applying fixed-point fitness checks. Tests exercise the full chain on synthetic datasets and reject any path that lacks executable computation. Host gate verification plus CI green status confirm the change before merge. Evidence consists of failing test runs without the update followed by passing output after the targeted addition. All steps remain additive and confined to documented paper flows.
