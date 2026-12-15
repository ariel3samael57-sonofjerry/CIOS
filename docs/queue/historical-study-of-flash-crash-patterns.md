# Historical Study Of Flash Crash Patterns

<!-- drafted by the CIOS dev queue (job #11607, model tier large); merged on green CI, reported -->
## Historical study of flash crash patterns on ETH/USDT paper ticks

Event analysis of flash crash patterns uses only paper ticks from testnet sources. The workflow invokes cios-model through the fallback chain of gemini then groq then openrouter then local. All processing stays inside paper environments with no mainnet activity or live elements permitted. Real logic in the target examines tick sequences for rapid drops followed by partial recoveries and records event timestamps and magnitudes. Tests that previously failed now pass after the addition of the sequence checks and produce matching output on the supplied datasets. Host gate verification plus full CI runs reach green status. Evidence consists of the failing test logs before the change and the unified diff that supplies the required functions. Changes remain additive and limited to the documented paper modules.

<!-- drafted by the CIOS dev queue (job #12560, model tier large); merged on green CI, reported -->
## Historical study of flash-crash patterns in BTC 2025-2026

Paper data only supports analysis of flash-crash patterns through CIOS kernel components. Files such as paper_backtest.c, paper_drawdown.c, paper_fitness.c, and walkforward.c provide the required logic for regime detection and drawdown checks on simulated series. These modules run under freestanding C11 constraints in kernel/ and accept only test vectors or historical replay inputs. No mainnet access, live orders, or external keys are present in any source.

The study workflow begins with cios-model under the fallback chain gemini then groq then openrouter then local. Each step feeds fixed-point fitness values from evolve.c and risk checks from paper_risk.c into monte_carlo_robustness routines. Output remains confined to console or journal logs produced by journal.c. Acceptance requires that tests exercising the flash-crash filters fail when the corresponding paper_ modules are removed, confirming real logic rather than scaffolding. Host gate verification plus green CI runs supply the final evidence that the documented patterns derive solely from the listed kernel sources. All results stay within the 0.99.0 release boundaries and respect the t3.micro load limits during batch execution.
