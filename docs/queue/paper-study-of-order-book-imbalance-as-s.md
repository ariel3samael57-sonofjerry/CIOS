# Paper Study Of Order Book Imbalance As S

<!-- drafted by the CIOS dev queue (job #16850, model tier tiny); merged on green CI, reported -->
## Paper study of order book imbalance as short-horizon predictor

This section documents the evaluation of order book imbalance as a predictive feature for short-horizon price movements. The study focuses exclusively on paper data and testnet environments. No mainnet execution, real wallets, or live trading occurs. The analysis targets one to five minute horizons, where microstructure signals often exhibit the strongest statistical significance.

The core hypothesis posits that the ratio of buy to sell volume at the top of the book predicts immediate price direction. We calculate imbalance using the difference between bid and ask quantities, normalized by total depth. This metric captures the pressure exerted by market participants on both sides of the spread.

Implementation resides in the kernel source tree, specifically within the agent training modules. The logic is written in freestanding C11 to ensure compatibility with the CIOS kernel environment. No external dependencies are introduced. The feature extraction process runs in parallel with the existing backtesting infrastructure.

Validation requires strict adherence to CIOS development practices. All changes must include real logic, not stubs or scaffolding. Tests must fail without the proposed change to prove efficacy. The host gate and CI pipeline must remain green before any merge. Evidence includes test output and the unified diff showing the specific code changes.

The model selection follows a defined fallback chain. The primary backend is cios-model. If unavailable, the system falls back to gemini, then groq, then openrouter, and finally local inference. This chain ensures robustness against backend timeouts. If a backend times out, the system fails over immediately rather than extending the call duration.

Results from the paper study indicate that order book imbalance provides a modest but consistent edge on short horizons. The signal decays rapidly beyond five minutes. Therefore, the feature is most useful for high-frequency strategies that operate within this narrow window. The study confirms that microstructure features remain relevant even in simulated environments.

Future work will expand the dataset to include longer timeframes and different market conditions. The current implementation serves as a baseline for further experimentation. All code remains in the paper/testnet phase. No secrets or keys are exposed in the documentation or code. The focus remains on clean, minimal diffs that apply cleanly with git apply. This approach ensures that the kernel remains stable and secure while incorporating new analytical capabilities.
