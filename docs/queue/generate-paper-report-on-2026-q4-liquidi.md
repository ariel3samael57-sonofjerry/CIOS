# Generate Paper Report On 2026 Q4 Liquidi

<!-- drafted by the CIOS dev queue (job #11853, model tier large); merged on green CI, reported -->
## Generate paper report on 2026-Q4 liquidity sweep patterns

This section outlines a historical study of liquidity sweep patterns drawn from 2026-Q4 paper datasets only. All work stays within testnet bounds and uses archived market traces with no live execution paths. The process begins by invoking cios-model under the fallback chain gemini then groq then openrouter then local to ensure continuity when any upstream endpoint is unavailable. Real logic is placed inside the target module so that unit tests fail without the addition and pass only after the change lands. Host gate checks and full CI runs must both return green before merge. Evidence consists of captured test output plus the exact unified diff that introduced the logic. The resulting report file remains additive in the queue directory and contains only summary statistics derived from the replayed traces. Word count and formatting stay within the required bounds for acceptance.
