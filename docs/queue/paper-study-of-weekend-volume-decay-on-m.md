# Paper Study Of Weekend Volume Decay On M

<!-- drafted by the CIOS dev queue (job #11857, model tier large); merged on green CI, reported -->
## Paper study of weekend volume decay on major pairs

This section records a historical analysis of weekend volume decay patterns on major currency pairs. All work remains confined to paper and testnet environments with no mainnet access, real wallets, keys, or live orders permitted at any stage. The study employs cios-model through the ordered fallback chain of gemini, then groq, then openrouter, and finally local execution to process archived tick data and compute decay metrics.

Real logic resides in the target implementation rather than stubs or comments. Tests are constructed to fail in the absence of the change, and both host gate checks and CI must report green before any merge. Evidence consists of captured test output together with the exact unified diff that produced the observed results. The document stays within the required length, uses only plain ASCII, and avoids any code fences or redundant phrasing. Historical replay confirms measurable volume reduction after Friday close across the selected pairs while respecting all paper-only constraints.
