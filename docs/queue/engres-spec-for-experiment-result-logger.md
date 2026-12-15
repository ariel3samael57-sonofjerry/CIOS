# Engres Spec For Experiment Result Logger

<!-- drafted by the CIOS dev queue (job #11508, model tier large); merged on green CI, reported -->
## ENGRES: Spec for experiment result logger in CIOS languages

ENGRES provides a minimal experiment result logger for CIOS kernel languages. It records fitness values, drawdown metrics, and regime signals from paper backtests only. All operations remain on testnet or simulated data with no external network calls beyond the defined fallback chain.

The logger uses cios-model first, then falls back to gemini, groq, openrouter, and finally a local stub. Each invocation logs timestamp, equity curve summary, and acceptance flags. Real logic must reside in the target file; stubs or comment placeholders are rejected.

Acceptance requires that tests fail without the implementation, pass after the change, and satisfy host gate plus CI checks. Evidence consists of test output plus the exact diff that produced the green run. Changes stay additive and respect the t3.micro load guard. No mainnet activity, keys, or live orders are permitted at any stage. The design favors the smallest complete solution that meets these constraints.
