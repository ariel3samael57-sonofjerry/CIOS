# Paper Study Of Funding Rate Arbitrage Wi

<!-- drafted by the CIOS dev queue (job #14514, model tier large); merged on green CI, reported -->
## Paper study of funding rate arbitrage windows on perpetuals

This section reviews historical test data for funding rate arbitrage windows on perpetual contracts. All work stays within paper or testnet bounds using only archived price series and recorded funding payments. No live execution paths, wallet access, or external keys are referenced. CIOS paper modules such as paper_fitness, paper_risk, and paper_drawdown supply the evaluation harness. The study applies cios-model with the ordered fallback chain gemini then groq then openrouter then local to generate regime filters and window scorers. Real logic is placed inside the target files so that unit tests fail when the change is absent. Host gate checks plus full CI runs must pass before any merge. Evidence consists of test output logs together with the exact unified diff that introduced the measured improvement. Only additive changes to existing paper utilities are permitted.
