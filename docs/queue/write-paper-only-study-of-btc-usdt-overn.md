# Write Paper Only Study Of Btc Usdt Overn

<!-- drafted by the CIOS dev queue (job #10277, model tier large); merged on green CI, reported -->
## Write paper-only study of BTC/USDT overnight gap patterns

This section outlines a paper-only historical analysis of BTC/USDT overnight gap patterns. All work uses simulated data generated inside the kernel. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study runs through cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution. 

Kernel components supply the required logic. Files such as paper_backtest.c, monte_carlo.c, paper_fitness.c, and walkforward.c already contain the necessary simulation and evaluation routines. These routines execute the gap calculations, regime filters, and fitness scoring on synthetic price series only. Tests verify that the overnight gap metrics and stability checks produce expected outputs when the simulation path is active. 

Host gate checks and CI must both pass before any merge. Evidence consists of captured test output together with the unified diff that introduced the study driver. The implementation places real evaluation code in the target files rather than stubs or comments. All steps remain within the documented paper-only constraints and respect the t3.micro load guard during execution.
