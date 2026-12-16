# Paper Kraken Study Of Volume Profile Imp

<!-- drafted by the CIOS dev queue (job #14540, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of volume profile impact on 4h BTC entries

This section documents a paper-only historical analysis of volume profile effects on four-hour Bitcoin entry decisions within the CIOS kernel. All work remains confined to test data and simulated environments. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The study employs the cios-model pipeline with the ordered fallback chain of gemini, groq, openrouter, and local execution. Real logic resides in the target implementation rather than stubs or comments. Tests are constructed to fail in the absence of the intended change, and both host gate verification and CI status must reach green before acceptance. Evidence consists of captured test output together with the precise diff that produced the result.

Kernel sources under kernel/ supply the supporting paper kraken and fitness modules. Changes follow additive drive rules and unified diff format that applies cleanly via git apply. The analysis records volume profile metrics against walk-forward sessions and regime filters while respecting the t3.micro load guard. All outputs stay within documented paper constraints and avoid any external network calls beyond the specified model chain.
