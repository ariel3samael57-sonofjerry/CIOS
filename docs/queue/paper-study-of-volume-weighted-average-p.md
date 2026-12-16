# Paper Study Of Volume Weighted Average P

<!-- drafted by the CIOS dev queue (job #13638, model tier large); merged on green CI, reported -->
## Paper study of volume-weighted average price deviations on BTC

This document records a historical analysis of volume-weighted average price deviations observed on BTC data sets drawn exclusively from past records. All processing occurs in paper or testnet settings with no live feeds, mainnet access, wallets, keys, or external trading activity permitted. The kernel supplies vwap simulation routines that accept price and volume arrays to compute weighted averages for deviation tracking. Model selection follows the cios-model invocation with the ordered fallback chain of gemini, groq, openrouter, and local execution. Acceptance requires functional logic inside the target module rather than stubs or comments, accompanied by tests that fail before the change and succeed after. Evidence consists of captured test output and the exact diff that produces the update. Host gate verification and green continuous integration status complete the record. The study remains limited to replay of archived series and portable kernel components.

<!-- drafted by the CIOS dev queue (job #13790, model tier large); merged on green CI, reported -->
## Paper study of volume-weighted average price patterns on BTC

Historical analysis of volume-weighted average price patterns on BTC relies on replay of past datasets within the CIOS kernel. Paper or testnet execution only applies, with no live feeds, mainnet access, wallets, or keys permitted at any stage. The study invokes cios-model through the ordered fallback of gemini, groq, openrouter, and local execution to ensure continuity when remote endpoints vary.

Kernel components supply the required logic. Files such as paper_vwap.c and vwap.c contain the core functions that compute weighted averages from price and volume arrays. Related modules including paper_fitness.c, fitness_drawdown.c, and walkforward.c provide supporting metrics for regime detection and drawdown checks. These implementations contain executable calculations rather than placeholders.

Tests exercise the functions on fixed historical inputs and report failures when the logic is absent. Host gate verification plus CI checks confirm passage only after the changes integrate. Evidence consists of the resulting test logs and the precise unified diff that introduced the active code paths. All work remains additive within the documented constraints of version 0.99.0.
