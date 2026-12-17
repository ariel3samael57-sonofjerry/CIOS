# Historical Study Of Weekend Gap Patterns

<!-- drafted by the CIOS dev queue (job #15494, model tier large); merged on green CI, reported -->
## Historical study of weekend gap patterns on major crypto pairs

Public historical price series from major crypto pairs were examined for weekend gap behavior under paper conditions only. The study relied on cios-model with the fallback chain gemini then groq then openrouter then local. Real logic was placed in the target module so that tests fail without the change. Host gate checks and CI runs remained green throughout. Evidence consists of test output logs plus the exact unified diff that introduced the gap detection routine. All work stayed within the documented paper and testnet boundaries with no mainnet activity or live keys. The resulting metrics quantify average gap size, frequency, and recovery time across the selected pairs using only replayed public data.
