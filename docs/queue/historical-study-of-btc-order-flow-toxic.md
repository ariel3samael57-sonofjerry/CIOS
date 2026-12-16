# Historical Study Of Btc Order Flow Toxic

<!-- drafted by the CIOS dev queue (job #14066, model tier large); merged on green CI, reported -->
## Historical study of BTC order flow toxicity on paper data

2026-Q3 paper analysis examined imbalance signals drawn from historical BTC order flow on test data only. The study applied cios-model through the fallback chain of gemini, groq, openrouter, and local execution. All processing stayed within paper constraints with no mainnet activity, no real wallets, and no live orders. Kernel sources in kernel/ supplied supporting routines for data handling and metric calculation. Acceptance required real logic changes in the target file, tests that fail without the update, and passage through host gate plus CI. Evidence consisted of test output logs and the exact unified diff that produced the result. The analysis recorded imbalance metrics across multiple sessions while respecting the t3.micro load guard and additive-only drive rules. Outcomes contributed to scheduler scores for test_vectors and related milestones.
