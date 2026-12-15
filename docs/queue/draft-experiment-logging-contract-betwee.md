# Draft Experiment Logging Contract Betwee

<!-- drafted by the CIOS dev queue (job #12637, model tier large); merged on green CI, reported -->
## Draft experiment logging contract between SEAL and journal

This contract defines how SEAL components record experiment outcomes into the kernel journal for dataset tooling. All activity remains restricted to paper or testnet environments. No mainnet access, real wallets, keys, secrets, or live trading commands are permitted at any stage.

SEAL invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Each call logs the model choice, prompt hash, and result status directly into journal entries. The journal appends these records without overwriting prior data.

Acceptance requires functional logic inside the target module rather than stubs or comments. Tests must fail in the absence of the change and pass after it. Evidence consists of host gate output, CI results, and the exact diff that produced the passing state. Only additive journal writes are allowed.
