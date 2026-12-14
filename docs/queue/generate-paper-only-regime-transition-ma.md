# Generate Paper Only Regime Transition Ma

<!-- drafted by the CIOS dev queue (job #10898, model tier large); merged on green CI, reported -->
## Generate paper-only regime transition matrix from historical data

This section extends the ADX and EMA regime detection logic already present in the CIOS kernel. The work remains strictly paper or testnet. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The matrix is built from historical return series using the existing paper_regime_adx_threshold function in kernel/paper_regime.c together with walk_regime.c and paper_backtest.c. A cios-model call is issued first through gemini, then groq, then openrouter, and finally a local fallback when earlier providers are unavailable. The model receives only the required historical vectors and returns transition probabilities between regime states.

The resulting matrix is stored in a new document under docs/queue and is consumed by paper_fitness.c and fitness_drawdown.c for offline evaluation. All steps run inside the kernel build environment on a t3.micro instance. CI must pass before any merge. The change adds concrete logic rather than stubs or comments, and the added tests fail when the new matrix generator is removed. Host gate checks and full CI remain green after the update.
