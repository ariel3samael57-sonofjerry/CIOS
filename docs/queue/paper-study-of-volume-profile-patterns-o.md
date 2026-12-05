# Paper Study Of Volume Profile Patterns O

<!-- drafted by the CIOS dev queue (job #2198, model tier large); merged on green CI, reported -->
## Paper study of volume profile patterns on 2026-Q2 data

This report examines liquidity metrics from volume profile analysis on simulated 2026-Q2 datasets. All work stays within paper and testnet boundaries with no live connections or external accounts. The cios-model executes first through the gemini endpoint, then falls back through groq and openrouter before any local option. Volume nodes at high and low points were tracked to measure concentration of activity and its relation to spread stability. Value area calculations across sessions showed repeatable clusters that aligned with periods of lower volatility in the test records. Liquidity depth indicators derived from these profiles remained consistent when the same data slices were reprocessed. Model routing followed the ordered chain to avoid unnecessary local steps after prior remote attempts. The resulting metrics supply reference points for further controlled study of pattern behavior without introducing external dependencies.
