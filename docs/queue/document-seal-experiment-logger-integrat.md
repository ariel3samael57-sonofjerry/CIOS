# Document Seal Experiment Logger Integrat

<!-- drafted by the CIOS dev queue (job #6080, model tier large); merged on green CI, reported -->
## Document SEAL experiment logger integration points

The SEAL experiment logger records outcomes from kernel components during paper or testnet runs only. It attaches to the observation ring defined in kernel/observe.c to capture events without external dependencies. Journal entries flow through the log function in kernel/journal.c for sequence tracking. Fitness calculations from kernel/evolve.c supply base and turnover values for milli-unit scoring. Job results route via the run_one entry in kernel/claim.c to update scheduler tallies. All paths stay inside freestanding C11 sources such as kernel/panic.c and kernel/sched.c. The cios-model fallback proceeds from gemini to groq then openrouter and local. Acceptance requires actual logic changes that produce failing tests until applied, followed by host gate approval and green CI. Evidence consists of test output paired with the exact diff. No mainnet activity, wallets, keys, or live orders occur at any point.
