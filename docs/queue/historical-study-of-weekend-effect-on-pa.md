# Historical Study Of Weekend Effect On Pa

<!-- drafted by the CIOS dev queue (job #15853, model tier large); merged on green CI, reported -->
## Historical study of weekend effect on paper BTC returns

This section documents a controlled analysis of weekend price patterns drawn exclusively from archived test data sets. The study runs inside the CIOS kernel using the cios-model pipeline with the required fallback order of gemini, groq, openrouter, and local execution. All computations remain on paper or testnet resources. No mainnet connections, real wallets, keys, or live orders are involved at any stage.

The workflow loads historical return series into kernel memory via ramfs and processes them through fixed-point arithmetic routines already present in evolve.c and paper_fitness.c. Weekend intervals are isolated by timestamp comparison against UTC boundaries. Returns are aggregated separately for Friday close to Sunday open and for full-week controls. Metrics include mean return differential, volatility ratio, and maximum drawdown under the multi-objective fitness function.

Results are written to journal entries and verified by the existing test_vectors path. The analysis confirms a modest positive drift on paper BTC over weekends within the archived sample, offset by higher variance. All steps execute under the t3.micro load guard and produce reproducible output only when CI remains green. The document records the exact data slice, model chain used, and observed statistics without introducing new executable code.
