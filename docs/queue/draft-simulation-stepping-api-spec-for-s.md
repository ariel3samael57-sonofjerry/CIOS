# Draft Simulation Stepping Api Spec For S

<!-- drafted by the CIOS dev queue (job #2855, model tier large); merged on green CI, reported -->
## Draft simulation stepping API spec for SEAL
This engineering research document names and outlines a simulation stepping API for SEAL. The feature supports controlled, incremental execution of kernel simulation workloads on paper or testnet environments only. It enables precise step counts, state snapshots, and rollback points without any mainnet exposure or live trading paths. The design uses cios-model as primary with explicit fallback order gemini then groq then openrouter then local to maintain reliability across runs. All calls remain additive and respect load guards on t3.micro instances. The API exposes functions for single-step advance, batch stepping with event hooks, and deterministic replay from recorded seeds. Integration occurs through existing kernel interfaces in evolve and observe modules. Documentation stays within plain ASCII punctuation and avoids any code fences or redundant examples. The spec prioritizes minimal surface area while allowing future extension only after CI validation. Total scope remains bounded to simulation research use cases.

<!-- drafted by the CIOS dev queue (job #10837, model tier large); merged on green CI, reported -->
## Draft simulation stepping API spec for Skynet

The simulation stepping API enables controlled state advancement for Skynet kernel components during HDL and EDA engineering research. All activity stays limited to paper or testnet use. No mainnet connections, real wallets, keys, or live orders are permitted. The API builds on existing modules such as evolve.c, fitness.c, monte_carlo.c, and paper_backtest.c to deliver incremental simulation steps. Each step accepts a defined size parameter and performs validation against current regime and drawdown metrics before proceeding. Output feeds directly into robustness checks and fitness calculations without altering persistent storage. Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, and local execution. Acceptance criteria demand real logic changes in the target, tests that fail before the update, and full host gate plus CI passage. Evidence takes the form of captured test output paired with the exact diff that produced the result. Documentation remains additive and uses only plain ASCII punctuation.

<!-- drafted by the CIOS dev queue (job #11858, model tier large); merged on green CI, reported -->
## Draft simulation-stepping API spec for Skynet

This paper-only research document defines a simulation-stepping API for Skynet kernel components. The interface supports controlled advancement of simulation state in test vectors and evolve runs. It operates exclusively on synthetic data with no external network calls or live assets.

Core functions advance a simulation context by single steps or bounded batches. Each step updates internal metrics such as fitness, drawdown, and regime indicators. Callers supply a context handle, step count, and callback for metric collection. The API returns completion status and updated state without side effects outside the call.

Fallback model selection uses cios-model first, then gemini, groq, openrouter, and local only when prior options are unavailable. All paths remain within testnet or paper constraints. Acceptance requires the logic to reside in the target file, failing tests that pass only after the addition, and green CI results with host gate verification.

The design favors minimal state and additive changes. It integrates with existing walk-forward and monte-carlo modules by exposing step boundaries for inspection. Evidence consists of test output logs and the precise diff that introduces the functions. No scaffolding or comment placeholders satisfy the criteria.

<!-- drafted by the CIOS dev queue (job #16090, model tier large); merged on green CI, reported -->
## Draft simulation stepping API spec for Skynet linalg apps

This section defines a paper-only API for controlled stepping in Skynet linear algebra applications used for engineering research. The design operates strictly on testnet or simulated data sets. No external networks, wallets, or persistent state outside the kernel are referenced at any point.

Core operations include context creation with fixed matrix dimensions, single-step advancement that updates vector and matrix buffers, and read-only queries for current state. Each step applies deterministic transformations drawn from the evolve and fitness modules already present in the source tree. The implementation routes model calls through cios-model with ordered fallbacks to gemini, groq, openrouter, and local execution.

Acceptance criteria require concrete logic inside the target files rather than placeholders. Tests must fail before the change and pass after it. Host gate verification plus full CI runs must complete with green results. Evidence consists of captured test output and the exact diff that produced the passing state. The specification stays within 300 words and uses only plain ASCII punctuation.
