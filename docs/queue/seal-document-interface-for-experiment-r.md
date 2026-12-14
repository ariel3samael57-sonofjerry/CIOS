# Seal Document Interface For Experiment R

<!-- drafted by the CIOS dev queue (job #10158, model tier large); merged on green CI, reported -->
## SEAL: Document interface for experiment result logging

SEAL provides a stdlib contract for research tooling that records experiment outcomes in CIOS. The interface accepts structured result data from paper or testnet runs only. It rejects any mainnet activity, real wallets, keys, secrets, or live trading commands. Implementation uses cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution. 

The contract requires real logic inside the target file. No stubs, comment-only sections, or scaffolding changes satisfy acceptance. Tests must fail without the added logic and pass after the change. Host gate checks and full CI must both report green status. Evidence consists of captured test output together with the exact diff that produced the passing state. 

All calls remain additive. Existing files receive only new logging paths that preserve prior behavior. The interface records metrics such as fitness scores, drawdown values, and regime flags while enforcing the paper-only boundary at every entry point. Result files stay inside designated queue directories and carry timestamps for later review.
