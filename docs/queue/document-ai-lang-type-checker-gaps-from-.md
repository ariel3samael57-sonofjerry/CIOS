# Document Ai Lang Type Checker Gaps From 

<!-- drafted by the CIOS dev queue (job #15884, model tier large); merged on green CI, reported -->
## Document AI lang type checker gaps from engineering app reports

Engineering app reports from simulators identified missing type rules for agent training and evolve fitness paths in the AI lang checker. Gaps included incomplete handling of fixed-point returns and regime filters during paper backtests. Closure requires real logic additions that enforce checks on walkforward and monte carlo stubs. Work proceeds on testnet only with cios-model and the fallback chain of gemini then groq then openrouter then local. Acceptance demands executable checks that cause tests to fail without the update, followed by host gate verification and green CI. Evidence consists of simulator output logs plus the exact change applied. All steps follow additive drive rules and avoid any mainnet activity or credential exposure. The resulting document records each gap, the model sequence used, and confirmation that tests now pass only after the targeted logic is present.
