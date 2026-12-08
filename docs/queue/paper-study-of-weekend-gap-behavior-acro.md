# Paper Study Of Weekend Gap Behavior Acro

<!-- drafted by the CIOS dev queue (job #4560, model tier large); merged on green CI, reported -->
## Paper study of weekend gap behavior across major pairs

This paper study reviews weekend gap behavior across major currency pairs using only archived test data. All work stays within paper or testnet bounds with no mainnet activity or live orders. The cios-model handles processing through the fallback chain of gemini then groq then openrouter then local execution. Summary statistics from the archive cover gap size distributions, frequency per pair, and average recovery times over repeated 30-day windows. Pairs examined include those common in mean-reversion tests. Outcomes update risk budget and fitness modules without any real asset movement. The approach keeps every addition small, local, and testable before any later milestone review. Archive queries remain read-only and produce plain text reports for later integration. No secrets or external keys enter the workflow at any stage.
