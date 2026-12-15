# Write Engineering App Gap Report Templat

<!-- drafted by the CIOS dev queue (job #9672, model tier large); merged on green CI, reported -->
## Engineering App Gap Report Template for Missing Simulation Hooks

This template closes the app feedback loop for CIOS kernel components that lack required simulation hooks. It applies only to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. The process uses cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution.

The report identifies gaps in files such as kernel/paper_backtest.c, kernel/paper_evolve_fitness.c, kernel/walkforward.c, and kernel/strategy_robustness.c. It requires real logic additions that pass host gate checks and keep CI green. Tests must fail without the change and succeed after it. Evidence consists of test output logs plus the exact diff that produced the result.

Reports stay between 120 and 300 words. They begin with a level-two heading, use plain ASCII punctuation, and contain no code fences or redundant text. Each entry lists the target file, the missing hook, the failing test name, and the measured outcome before and after the minimal edit. Only additive changes to Drive files are allowed. The template enforces the smallest complete solution that meets acceptance criteria without extra cycles or scaffolding.

<!-- drafted by the CIOS dev queue (job #12840, model tier large); merged on green CI, reported -->
## Write engineering app gap report template

This template guides creation of gap reports for future CIOS engineering applications. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted at any stage. Reports must specify use of the cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution.

Acceptance requires genuine logic placed directly in the target file. Stubs, comment-only sections, or scaffolding changes are rejected. Tests must fail in the absence of the proposed change. Host gate checks and full CI runs must complete with green status. Evidence consists of captured test output together with the exact unified diff that produced the passing result.

Reports stay between 120 and 300 words. They open with a level-two heading and employ only plain ASCII punctuation. No code fences appear. Each report records the precise failure mode observed before the change and the measured improvement after application. Only minimal, necessary text is included.
