# Decision Note On Seal Vs Skynet Separati

<!-- drafted by the CIOS dev queue (job #6365, model tier large); merged on green CI, reported -->
## Decision note on SEAL vs Skynet separation

The separation decision keeps SEAL logic distinct from Skynet core paths. All work remains on paper or testnet only. No mainnet activity, wallets, keys, or live orders are permitted at any stage. Model selection follows the ordered fallback of cios-model, gemini, groq, openrouter, then local. Real implementation must reside in the target file with passing tests that fail before the change. Host gate checks and full CI must both report green before merge. Evidence consists of test output plus the exact diff that produced the result. Changes stay additive and confined to allowed directories. Unified diffs must apply cleanly without three-way merges. The approach avoids stubs, comment placeholders, and scaffolding. Only minimal complete edits are accepted. This structure reduces repeated failures observed in prior junk patches and enforces the required evidence standard for every accepted update.
