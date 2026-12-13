# Paper Kraken Add Volume Weighted Average

<!-- drafted by the CIOS dev queue (job #9154, model tier large); merged on green CI, reported -->
## Paper Kraken: Add volume-weighted average price study on 2026-Q2 data

Paper Kraken requires a volume-weighted average price study limited to 2026-Q2 historical data. The work stays strictly paper-only and uses testnet paths exclusively. No mainnet access, real wallets, keys, or live orders are permitted at any stage.

Implementation calls cios-model through the ordered fallback chain of gemini, groq, openrouter, and local. The change must place executable logic inside the target file rather than comments or empty scaffolding. Tests must fail in the absence of the update and pass once the logic is present. Host gate checks and full CI must both report green before merge.

Evidence consists of captured test output together with the applied unified diff. The document records the exact steps taken, the model responses received, and the verification that the new study produces correct volume-weighted results on the supplied 2026-Q2 series. All activity follows additive drive rules and avoids any deletion or overwrite of existing files.
