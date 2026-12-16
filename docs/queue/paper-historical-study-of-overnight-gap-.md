# Paper Historical Study Of Overnight Gap 

<!-- drafted by the CIOS dev queue (job #13323, model tier large); merged on green CI, reported -->
## Paper historical study of overnight gap effects on crypto

This section describes a paper historical study of overnight gap effects on crypto price series. The work supports refinement of paper strategies inside the CIOS kernel. All activity stays limited to paper or testnet runs. No mainnet access, real wallets, keys, secrets, or live orders are allowed at any point.

The study ingests historical returns through existing modules such as paper_backtest.c, paper_drawdown.c, and walkforward routines. Gap size is measured against equity curves and maximum drawdown values already present in fitness_drawdown.c and paper_mae.c. Results update regime filters and position sizing logic without altering core scheduler or memory paths.

Model selection follows the cios-model chain with ordered fallbacks to gemini, groq, openrouter, and local execution. Changes require real logic in the target, tests that fail before the edit, and green status from host gate plus CI. Evidence consists of test output logs together with the exact unified diff that produced the update. Only additive edits to documented kernel sources are accepted.
