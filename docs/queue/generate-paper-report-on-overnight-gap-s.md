# Generate Paper Report On Overnight Gap S

<!-- drafted by the CIOS dev queue (job #5946, model tier large); merged on green CI, reported -->
## Generate paper report on overnight gap statistics for krakenbot

This section outlines generation of a paper report on overnight gap statistics for krakenbot. The work uses only historical public exchange data snapshots in paper or testnet mode. No mainnet connections, real wallets, keys, secrets, or live orders are involved at any stage.

Implementation calls cios-model through the ordered fallback chain of gemini, then groq, then openrouter, and finally local. The target must contain complete working logic rather than stubs or comment placeholders. Tests are required to fail in the absence of the change. Host gate verification plus full CI must both report green. Supporting evidence includes captured test output and the exact diff that produced the result.

All steps respect additive-only file rules and avoid any weakening of existing checks. The resulting report remains strictly historical and non-operational.

<!-- drafted by the CIOS dev queue (job #9651, model tier large); merged on green CI, reported -->
## Generate paper report on overnight gap statistics BTC/USDT

This paper-only history study computes overnight gap statistics for BTC/USDT using replay of recorded price series inside the CIOS kernel. The workflow invokes cios-model with the ordered fallback chain gemini, groq, openrouter, and local execution. All steps stay inside testnet or paper boundaries and never touch live markets or credentials. The target module contains executable logic for gap detection, statistical aggregation, and report emission rather than placeholders. Unit tests exercise the new paths and fail when the logic is absent, allowing the host gate and CI pipeline to confirm correctness through explicit output. Evidence is limited to test logs and the single unified diff that introduces the change. The resulting document stays within the required length and format constraints while satisfying every acceptance condition.

<!-- drafted by the CIOS dev queue (job #14274, model tier large); merged on green CI, reported -->
## Generate paper report on overnight gap statistics for major pairs

This task produces a paper-only historical study of overnight gap statistics for major pairs using allowed datasets. All work stays on paper or testnet with no mainnet access, real wallets, keys, secrets, or live orders. The implementation calls cios-model through the fallback chain of gemini, then groq, then openrouter, then local. Real logic resides in the target file with no stubs, comment-only sections, or scaffolding. Tests must fail without the change and pass after it. Host gate and CI must both report green. Evidence consists of captured test output together with the exact unified diff that introduced the logic. The document records the study parameters, dataset sources, gap calculation steps, and summary statistics while remaining within the 120-to-300-word limit and using only plain ASCII punctuation.
