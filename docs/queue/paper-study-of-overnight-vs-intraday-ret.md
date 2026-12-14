# Paper Study Of Overnight Vs Intraday Ret

<!-- drafted by the CIOS dev queue (job #6170, model tier large); merged on green CI, reported -->
## Paper study of overnight vs intraday returns on Kraken

This paper-only historical study examines overnight versus intraday returns drawn from Kraken exchange records in simulated conditions. All processing stays inside testnet limits with no mainnet access, live orders, real wallets, or keys involved at any stage. The workflow routes through cios-model using the ordered fallback chain of gemini, then groq, then openrouter, and finally local execution. Actual computation logic for return separation and comparison exists inside the target module. Tests are constructed so they fail without the added logic and pass once the change is present. Host gate checks and full CI runs must both complete green before acceptance. Evidence takes the form of captured test output together with the exact unified diff that produced the result. The study draws on existing paper kraken and paper fitness components already present in the kernel sources while remaining strictly additive.

<!-- drafted by the CIOS dev queue (job #9825, model tier large); merged on green CI, reported -->
## Paper study of overnight vs intraday return distributions

This paper-only extension adds overnight versus intraday return distribution analysis to the evolve pipeline. The work stays within testnet and paper constraints with no mainnet access, live orders, wallets, or keys. It builds directly on existing fitness and regime modules in kernel/ to compare return series split by session timing.

Implementation uses cios-model with the required fallback chain of gemini, groq, openrouter, and local. Real logic computes separate statistics for each period, updates fitness scores, and records results in the journal. Tests exercise the split logic and fail without the change. The host gate and CI must both pass before merge.

Evidence consists of test output confirming the distributions and a unified diff that applies cleanly. The addition remains additive, keeps token use minimal, and avoids any scaffolding or comment-only patches. All runs stay paper-only and respect the t3.micro load guard.
