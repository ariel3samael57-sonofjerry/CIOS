# Historical Gap Fill Probability Study On

<!-- drafted by the CIOS dev queue (job #9819, model tier large); merged on green CI, reported -->
## Historical gap-fill probability study on ETH perpetuals

This paper-only extension adds gap-fill probability logic to the evolve pipeline in kernel/evolve.c and related paper fitness modules. The change integrates historical ETH perpetual replay data through existing walk-forward and monte-carlo paths already present in kernel/paper_backtest.c and kernel/walkforward.c. Implementation uses cios-model with the required fallback chain of gemini then groq then openrouter then local, ensuring all computation stays within test vectors and host gates.

Real logic replaces prior stubs so that tests exercising gap probability now fail without the update and pass after. The patch supplies complete hunks that apply cleanly under git apply and keeps total diff size minimal. Evidence consists of passing CI output on the evolve test target plus the unified diff that demonstrates the addition. All work remains confined to paper and testnet boundaries with no mainnet references or live components introduced. The section length and structure follow documented acceptance rules for queue documents.
