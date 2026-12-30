# Add Flash Crash Impact Study To Paper Sl

<!-- drafted by the CIOS dev queue (job #17526, model tier tiny); merged on green CI, reported -->
## [requeue #8920] Add flash crash impact study to paper slippage models

This task requires integrating a flash crash impact study into the existing paper slippage models for the krakenbot. The work is strictly limited to paper and testnet environments. No mainnet access, real wallets, live trading, or secret management is permitted. The implementation must use the cios-model with a defined fallback chain: gemini, then groq, then openrouter, then local.

The original branch for this task is missing from both origin and local repositories. Therefore, the current file paths and targets must be verified before any edits are made. The solution must contain real logic in the target files. Stubs, comment-only changes, or scaffolding diffs are prohibited. The change must be accompanied by tests that fail without the modification. The host gate and CI must pass before the task is considered complete. Evidence must include test output and the specific diff showing the change.

The implementation should focus on historical analysis of flash crashes to refine slippage models. This involves processing historical data to identify patterns during market volatility. The code must be robust and handle edge cases where data might be missing or inconsistent. The fallback chain ensures that if one model provider fails or times out, the system automatically switches to the next available provider. This prevents single points of failure and ensures continuous operation.

The development process must adhere to strict quality standards. Every token used must contribute to the solution. Redundant calls or excessive output are defects. The patch must be a unified diff that applies cleanly with git apply. The diff should be minimal and complete, avoiding unnecessary changes. The tests must be specific to the new functionality and must verify that the slippage models correctly account for flash crash scenarios.

The final deliverable is a working implementation that passes all tests and CI checks. The documentation should clearly describe the changes and their impact on the slippage models. The evidence provided must be sufficient to verify that the task was completed correctly. This approach ensures that the work is reliable, maintainable, and aligned with the project's standards. The focus remains on improving the accuracy of the slippage models through rigorous historical analysis.
