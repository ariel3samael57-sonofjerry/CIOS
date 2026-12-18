# Write Design Note For Dataset Tooling In

<!-- drafted by the CIOS dev queue (job #6086, model tier large); merged on green CI, reported -->
## Design Note for Dataset Tooling in CIOS Languages

Dataset tooling in CIOS languages supports paper-only research workflows for kernel sources in kernel/. The design centers on cios-model with an explicit fallback chain of gemini, groq, openrouter, and local execution. All operations remain restricted to testnet or simulated environments with no mainnet access, real wallets, keys, or live orders permitted at any stage.

Real logic must reside in the target files rather than stubs or comments. Changes require accompanying tests that fail in the absence of the update, followed by host gate verification and green CI results. Evidence consists of test output logs plus the exact diff that produced the passing state.

Tooling draws from existing components such as dataset_loader.c, csv_reader.c, and paper_backtest.c to ensure additive, minimal modifications. Each addition earns its place by enabling verifiable fitness evaluation or regime analysis without redundant paths. The approach favors remote model resolution when local inference would violate load constraints. Acceptance occurs only after documented test passage and CI confirmation.
