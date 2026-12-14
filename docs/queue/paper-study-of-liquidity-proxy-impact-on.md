# Paper Study Of Liquidity Proxy Impact On

<!-- drafted by the CIOS dev queue (job #11255, model tier large); merged on green CI, reported -->
## Paper study of liquidity proxy impact on simulated slippage

Historical review of liquidity proxy effects on simulated slippage draws exclusively from testnet data and paper-only modules in the CIOS kernel. Sources include kernel/paper_slippage.c, kernel/paper_partial_fill.c, kernel/paper_position_manager.c, kernel/paper_risk.c, and kernel/slippage_replay.c. All analysis stays within freestanding C11 constraints and avoids any mainnet access, live orders, wallets, or keys.

The study applies cios-model through the fallback chain of gemini, then groq, then openrouter, then local execution. Metrics track how proxy depth and spread values alter replay outcomes in synthetic order books. Changes target real logic paths only. Tests must fail without the update, host gate checks must pass, and CI must remain green before any merge. Evidence consists of test output logs plus the exact unified diff that produces the measured difference in slippage estimates. No scaffolding or comment-only edits qualify. The review records outcomes under the t3.micro load guard and logs results for scheduler scoring.
