## Paper Krakenbot Multi-Objective Fitness Pareto Archive

This paper-only study defines a krakenbot using multi-objective fitness with Pareto archive. All work stays on testnet or paper mode. No mainnet, no live keys, no real orders.

Objectives tracked are latency, drawdown, and coverage. The archive stores non-dominated solutions only. Each generation updates the front by dominance checks and crowding distance. Selection pulls from the archive to maintain diversity.

Fallback chain routes model calls through gemini then groq then openrouter then local. No secrets are stored. CI runs only on green workflows. Changes remain additive in Drive.

Test vectors confirm archive size stays bounded and dominance is computed correctly. Without the Pareto step the population collapses to single-objective greed. The diff adds the archive logic and the test that fails on the prior stub.

Total word count kept under limit. Plain ASCII only. No fences.
