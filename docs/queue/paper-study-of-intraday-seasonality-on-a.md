# Paper Study Of Intraday Seasonality On A

<!-- drafted by the CIOS dev queue (job #17448, model tier tiny); merged on green CI, reported -->
## [requeue #8680] Paper study of intraday seasonality on altcoin pairs

This document tracks a paper-only historical analysis of intraday seasonal patterns across altcoin trading pairs. The study uses only public historical data and testnet simulations; no mainnet access, real wallets, keys, or secrets are involved. The work was previously attempted on branch ec2/q-8680-paper-study-of-intraday-seasonality-on-a which is missing from both origin and local; no prior changes landed.

The study will implement real analytical logic for detecting recurring intraday volume and volatility patterns, not stubs or scaffolding. Acceptance requires that tests fail without the implementation, the host gate passes, and CI is green. Evidence must include test output and a unified diff showing the actual change.

Model inference uses the cios-model fallback chain: gemini first, then groq, then openrouter, then local. If a backend times out, the chain fails over to the next remote rather than extending a single call past its configured cap. All guards remain untouched. The deliverable is a verifiable, reproducible research artifact suitable for paper or testnet review only.
