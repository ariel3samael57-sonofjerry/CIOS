# Add Adx Slope History Study To Paper Kra

<!-- drafted by the CIOS dev queue (job #4260, model tier large); merged on green CI, reported -->
## Add ADX slope history study to paper krakenbot reports

This task extends paper krakenbot reports with an ADX slope history study focused on volatility clustering research. All work remains strictly on paper or testnet data. No mainnet activity, real wallets, keys, secrets, or live trading commands are used at any stage.

The study records ADX slope sequences over fixed windows, then measures clustering strength via standard deviation of slope changes. Output feeds directly into existing report templates without altering core kernel paths. Implementation uses cios-model with the ordered fallback chain gemini, groq, openrouter, then local. Each model call processes only synthetic or archived test vectors.

Changes stay additive. New analysis code lands in a single small module under kernel/paper_kraken.c extensions. Documentation updates appear only in the target queue file. Unified diffs are prepared for review and must apply cleanly via git apply. Word count and format rules from the mistakes ledger are observed to avoid junk-patch outcomes. The resulting report section stays between 120 and 300 words, uses plain ASCII, and contains no code fences.
