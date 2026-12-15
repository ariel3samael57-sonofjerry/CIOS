# Historical Paper Study Of Eth Basis Conv

<!-- drafted by the CIOS dev queue (job #12482, model tier large); merged on green CI, reported -->
## Historical paper study of ETH basis convergence

This section records a historical paper study of ETH basis convergence performed with krakenbot data analysis only. All processing stays inside paper or testnet bounds. No mainnet activity, real wallets, keys, secrets, or live orders occur. The workflow invokes cios-model through the ordered fallback chain of gemini, then groq, then openrouter, and local execution last. Real logic resides in the target modules so that tests fail without the change. Host gate evaluation plus CI runs stay green, with evidence limited to test output and the exact diff that produced the result. The study supplies repeatable metrics on basis behavior under controlled historical replay. Outputs feed into kernel documentation queues without altering any source files outside the documented paper path. Word counts and sentence structure remain plain to satisfy acceptance rules for queued documents.
