# Write Design Note For Dataset Loader Stu

<!-- drafted by the CIOS dev queue (job #12910, model tier large); merged on green CI, reported -->
## Design Note for Dataset Loader Stub in Skynet Experiment Tooling

This note outlines the addition of functional dataset loading logic to support research applications in Skynet experiment tooling. The work targets paper or testnet environments exclusively. No mainnet activity, real wallets, keys, secrets, or live trading commands are permitted at any stage.

The loader will employ the cios-model with an explicit fallback sequence of gemini, grok, openrouter, and local execution. Real processing replaces any prior placeholder behavior. Tests must demonstrate failure in the absence of the update and pass once the change is present. Host gate verification plus full CI passage supply the required evidence through captured test output and the corresponding diff.

The approach follows established CIOS practices by keeping the scope minimal, confirming each token and line earns its place, and avoiding repeated or redundant steps. Changes remain additive. The resulting document stays within bounds of 120 to 300 words using plain ASCII punctuation and no code fences. Mid-path verification precedes any final commit to ensure the patch applies cleanly under git apply.
