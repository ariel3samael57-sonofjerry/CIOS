# Draft Spec For Experiment Result Logger 

<!-- drafted by the CIOS dev queue (job #6754, model tier large); merged on green CI, reported -->
## Draft spec for experiment result logger in CIOS research kit

The experiment result logger serves as a dataset tooling primitive for CIOS research. It records outcomes from paper or testnet runs only. No mainnet activity, real wallets, keys, secrets, or live starts are permitted at any stage. The implementation relies on cios-model with an explicit fallback chain of gemini followed by groq, then openrouter, and finally local execution.

Core logic must reside in the target file with no stubs, comment placeholders, or scaffolding. Tests are required to fail in the absence of the change. All submissions pass through host gate verification and must produce green CI results. Evidence consists of captured test output together with the precise diff that introduced the working code.

The logger stores structured records of job outcomes, fitness values, and regime indicators while respecting load limits on t3.micro instances. Changes remain additive and confined to allowed directories. Every token and line earns its place through minimal, verifiable edits that apply cleanly under git.
