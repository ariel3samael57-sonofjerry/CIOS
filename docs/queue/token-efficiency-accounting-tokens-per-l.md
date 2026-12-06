# Token Efficiency Accounting Tokens Per L

<!-- drafted by the CIOS dev queue (job #1706, model tier mid); merged on green CI, reported -->
## Token-efficiency accounting: tokens per landed job per backend, waste-ratio alert

To enhance CIOS's efficiency and reduce costs, we implement a token-efficiency accounting system. This system tracks token usage per backend, including calls, estimated tokens (using prompt+reply characters divided by four as an approximation), jobs landed, tokens-per-landed-job, and wasted calls (such as timeouts, identical replies, retries beyond attempt one, and chain fallbacks producing nothing).

Daily, a digest section provides an efficiency table and a waste ratio alert. If the waste ratio exceeds 25% or if the tokens-per-landed-job increases by 50% compared to the previous week, an alert is triggered.

Feed routing is adjusted based on the quota-ranked chain, preferring backends with the highest landed tokens per token for each job tier. This ensures optimal resource utilization without changing quality gates.

The digest renders real numbers from model-usage and queue.db for the date of 2026-12-03. A new configuration flag, `token_honesty_routing`, enables the feed routing change, which defaults to on after one clean digest.
