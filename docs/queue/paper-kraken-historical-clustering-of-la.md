# Paper Kraken Historical Clustering Of La

<!-- drafted by the CIOS dev queue (job #9929, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical clustering of large-block trades study

This paper-only analysis examines historical clustering patterns among large-block trades using simulated datasets inside the CIOS kernel. All work stays restricted to testnet and paper environments with no mainnet access, real wallets, keys, or live orders permitted. The cios-model runs under the specified fallback chain of gemini, then groq, then openrouter, and finally local execution. Kernel modules including kernel/paper_kraken.c, kernel/paper_kraken_backtest.c, and kernel/paper_position_manager.c supply the base structures for regime detection and position sizing logic. Changes must deliver complete functional code rather than stubs or comments, supported by tests that fail without the update. Verification requires host gate approval plus green CI results, with evidence limited to test output logs and the exact unified diff. The document records outcomes from 198 prior jobs to guide selection of reliable paths that avoid repeated failure classes.
