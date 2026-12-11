# Paper Study Of Cross Pair Lead Lag Relat

<!-- drafted by the CIOS dev queue (job #7564, model tier large); merged on green CI, reported -->
## Paper study of cross-pair lead-lag relationships 2025-2026

Correlation analysis on public datasets forms the core of this paper study for CIOS version 0.99.0. The work examines lead-lag patterns across asset pairs using only historical records available in open sources. All processing stays within paper or testnet boundaries with no connection to live markets or external accounts.

Analysis proceeds through cios-model under the ordered fallback of gemini, groq, openrouter, and local execution. Real logic must reside in the target files so that tests fail in the absence of the intended change. Host gate verification and full CI passage supply the required evidence through recorded test output and the applied diff.

The study records outcomes in the kernel journal and respects additive file rules in the documentation tree. Mid-path remote execution takes precedence when prior attempts produce unusable results. Word count and plain punctuation ensure the section meets documentation standards without excess tokens or repeated calls.

<!-- drafted by the CIOS dev queue (job #8066, model tier large); merged on green CI, reported -->
## Paper study of cross-pair lead-lag relationships on Kraken data

This paper-only historical research examines lead-lag patterns across Kraken trading pairs using archived depth and trade records. All analysis stays within testnet boundaries and employs no live orders, wallets, or keys. The workflow begins with cios-model under the fallback sequence gemini, groq, openrouter, then local execution. Existing modules such as paper_kraken.c, paper_backtest.c, paper_mae.c, and paper_position_manager.c supply the required statistical primitives and partial-fill models. 

Implementation adds concrete cross-pair correlation logic inside the target file rather than stubs or comments. Tests are written to fail until the new logic is present, after which host gate verification and CI checks confirm passage. Evidence consists of the failing test output before the edit, the passing output after, and the exact unified diff that produced the change. The study records regime filters, walk-forward windows, and multi-objective fitness weights drawn from paper_fitness.c and walkforward.c. Results remain strictly archival and support only offline refinement of scheduling and risk parameters.
