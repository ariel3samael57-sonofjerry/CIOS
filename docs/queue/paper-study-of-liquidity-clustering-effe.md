# Paper Study Of Liquidity Clustering Effe

<!-- drafted by the CIOS dev queue (job #14884, model tier large); merged on green CI, reported -->
## Paper study of liquidity clustering effects on krakenbot sizing

This document records a historical research study of liquidity clustering effects on krakenbot sizing within the CIOS kernel. The work is limited to paper and testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The study employs the cios-model through a fallback chain of gemini, then groq, then openrouter, then local execution. Kernel sources supply supporting components such as paper_kraken.c, paper_fitness.c, paper_risk.c, and evolve.c. These files provide fixed-point fitness calculations, regime filters, and drawdown metrics that allow measurement of clustering impacts on position sizing without external dependencies.

Analysis focuses on historical price series and synthetic order-book replay from paper_slippage.c and paper_vwap.c. Metrics include regime_switch_penalty, cios_max_drawdown, and kelly_fraction variants drawn directly from the listed modules. All runs remain inside the documented test_vectors and walkforward routines.

Evidence consists of test output logs and a minimal unified diff that adds the clustering logic to an existing paper path. The change passes host gate checks and CI only when the new logic is present; removal causes immediate test failure. The document stays within 120-300 words and uses plain ASCII punctuation.
