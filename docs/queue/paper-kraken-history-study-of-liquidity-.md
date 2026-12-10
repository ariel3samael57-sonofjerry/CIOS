# Paper Kraken History Study Of Liquidity 

<!-- drafted by the CIOS dev queue (job #6603, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of liquidity sweep patterns 2025-Q4

This paper-only analysis examines liquidity sweep patterns drawn from simulated 2025-Q4 datasets inside the CIOS kernel. All processing stays on testnet paths with no mainnet activity, real wallets, or external keys. The paper_kraken component records trade counts through its static integer variable and feeds results into fitness, risk, and regime modules such as paper_fitness, paper_risk, and paper_regime. Model selection follows the ordered fallback sequence of gemini, groq, openrouter, and local execution to maintain continuity. Acceptance depends on functional logic inside target files, failing tests that pass only after the update, and green status from host gates plus CI runs. Supporting evidence includes captured test output and the exact unified diff that produced the verified change. The study remains additive to existing kernel sources and respects load limits on the reference hardware.
