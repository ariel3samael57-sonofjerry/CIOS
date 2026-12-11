# Gap Report Missing Complex Number Suppor

<!-- drafted by the CIOS dev queue (job #7565, model tier large); merged on green CI, reported -->
## Gap report: missing complex number support in Skynet for EDA

Paper-only gap report from engineering app. No mainnet, no real wallets or keys, no secrets, no start-live. Skynet floating point module in kernel/skynet_fp.c supplies only equality checks for float32 values. No complex types, no arithmetic operators, and no conversion helpers appear in any kernel source. EDA workloads that rely on phase, magnitude, or frequency domain steps therefore lack required primitives.

Cios-model with fallback chain gemini then groq then openrouter then local was used to surface the omission. Acceptance requires real logic in the target, tests that fail without the change, host gate plus CI green, and evidence of test output together with the diff. Current state shows zero coverage for complex numbers, blocking multi-objective fitness paths that need vector rotation or spectral analysis.

The gap prevents completion of paper backtest and walk-forward validation steps listed in kernel/paper_backtest.c and kernel/walkforward.c. Addition of minimal complex support must occur only after host gate confirmation and must keep all changes additive.
