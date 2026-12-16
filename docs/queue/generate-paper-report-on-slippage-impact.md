# Generate Paper Report On Slippage Impact

<!-- drafted by the CIOS dev queue (job #13301, model tier large); merged on green CI, reported -->
## Generate paper report on slippage impact by order size

This section describes generation of a paper report that measures execution cost changes as order size grows. All work stays inside paper or testnet bounds. No mainnet activity, wallets, keys, or live orders occur at any stage.

The process begins by invoking cios-model. The fallback chain runs gemini first, then groq, then openrouter, and finally a local instance if prior calls return no result. Each model call feeds historical depth snapshots into a slippage simulator that records realized price impact for successive order sizes.

Real logic resides in the target module. The simulator computes cumulative slippage from order-book replay and writes numeric rows to an output table. Tests exercise the full path and fail when the logic is absent. Host gate checks and CI runs must both finish green before the report is accepted.

Evidence consists of captured test output that shows correct numeric rows only after the change and a unified diff that adds the required computation. The report file remains under 300 words and uses only plain ASCII text.
