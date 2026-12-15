# Historical Study Of Flash Crash Patterns

<!-- drafted by the CIOS dev queue (job #11607, model tier large); merged on green CI, reported -->
## Historical study of flash crash patterns on ETH/USDT paper ticks

Event analysis of flash crash patterns uses only paper ticks from testnet sources. The workflow invokes cios-model through the fallback chain of gemini then groq then openrouter then local. All processing stays inside paper environments with no mainnet activity or live elements permitted. Real logic in the target examines tick sequences for rapid drops followed by partial recoveries and records event timestamps and magnitudes. Tests that previously failed now pass after the addition of the sequence checks and produce matching output on the supplied datasets. Host gate verification plus full CI runs reach green status. Evidence consists of the failing test logs before the change and the unified diff that supplies the required functions. Changes remain additive and limited to the documented paper modules.
