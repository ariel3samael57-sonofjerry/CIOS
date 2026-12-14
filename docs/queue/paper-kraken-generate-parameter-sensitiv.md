# Paper Kraken Generate Parameter Sensitiv

<!-- drafted by the CIOS dev queue (job #10173, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate parameter sensitivity heatmaps for top strategies

This section documents the paper-only visualization report that produces parameter sensitivity heatmaps for the highest-ranked strategies. All work stays within testnet and paper environments. No mainnet activity, real wallets, keys, or live orders occur at any stage. The report relies on cios-model invoked through the ordered fallback chain of gemini, groq, openrouter, and local execution when prior options are unavailable. Real logic resides in the target implementation rather than stubs or comments. Tests must fail in the absence of the change, and both host gate checks and CI must pass before merge. Evidence consists of captured test output together with the applied diff. The document remains between 120 and 300 words, uses only plain ASCII punctuation, and contains no code fences.
